import argparse
import base64
import io
import json
import math
import plistlib
import re
import struct
import wave
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'build'
CATALOG = json.loads((OUT.parent / 'versions.json').read_text(encoding='utf-8-sig'))
REPOSITORY = 'paulovenoy/venoyShortcuts'
VERSION_URL = f'https://raw.githubusercontent.com/{REPOSITORY}/main/updates.txt'
actions = []
current_name = ''

def uid():
    return str(uuid.uuid4()).upper()

def ref(value):
    return {'WFSerializationType': 'WFTextTokenAttachment', 'Value': value}

def variable(name):
    return ref({'Type': 'Variable', 'VariableName': name})

def action(name, **params):
    # Text/URL parameters store variable references as token strings.
    for key in ('text', 'WFURL'):
        value = params.get(key)
        if isinstance(value, dict) and value.get('WFSerializationType') == 'WFTextTokenAttachment':
            params[key] = text_with('', value)
    ident = uid()
    params['UUID'] = ident
    actions.append({'WFWorkflowActionIdentifier': 'is.workflow.actions.' + name,
                    'WFWorkflowActionParameters': params})
    return ref({'Type': 'ActionOutput', 'OutputUUID': ident, 'OutputName': 'Resultado'})

def text_with(prefix, value, suffix=''):
    return {'WFSerializationType': 'WFTextTokenString', 'Value': {
        'string': prefix + '\ufffc' + suffix,
        'attachmentsByRange': {'{%d, 1}' % (len(prefix.encode('utf-16-le')) // 2): value['Value']}}}

def video_download_url(token, post_id):
    prefix = 'https://api.tikmate.app/download/'
    return {'WFSerializationType': 'WFTextTokenString', 'Value': {
        'string': prefix + '\ufffc/\ufffc.mp4',
        'attachmentsByRange': {
            '{%d, 1}' % len(prefix): token['Value'],
            '{%d, 1}' % (len(prefix) + 2): post_id['Value'],
        },
    }}

def setvar(name, value):
    action('setvariable', WFVariableName=name, WFInput=value)

def start_if(value, condition=100):
    group = uid()
    action('conditional', WFInput={'Type': 'Variable', 'Variable': value}, WFCondition=condition,
           GroupingIdentifier=group, WFControlFlowMode=0)
    return group

def end_if(group):
    action('conditional', GroupingIdentifier=group, WFControlFlowMode=2)

def fail(message):
    action('alert', WFAlertActionTitle=current_name, WFAlertActionMessage=message,
           WFAlertActionCancelButtonShown=False)
    action('exit')

def require(value, message):
    group = start_if(value, 101)
    fail(message)
    end_if(group)

def getkey(value, key):
    return action('getvalueforkey', WFInput=value, WFDictionaryKey=key,
                  WFGetDictionaryValueType='Value')

SERVICE = 'https://savetik.io'
MEDIA_HOSTS = r'(?:[a-z0-9-]+\.)*(?:snapcdn\.app|tiktokcdn(?:-[a-z0-9-]+)?\.com|savetik\.io)'
HREF = rf'\bhref\s*=\s*"((?i:https://{MEDIA_HOSTS})/[^"<>]+)"'
ANCHOR = r'<a\b'
INSIDE = r'(?:(?!</a>).)*?'
PATTERNS = [
    None,
    rf'(?is){ANCHOR}[^>]*?{HREF}[^>]*>{INSIDE}Download\s+MP3\b',
    rf'(?is){ANCHOR}(?=[^>]*\btitle\s*=\s*"Download\s+(?:Photo|Image)")[^>]*?{HREF}',
]
CREDITS = '💙 Venoy Studio\n🔹 Instagram: @venoystudio\n🌐 venoystudio.online'

def literal(text):
    return {'WFSerializationType': 'WFTextTokenString', 'Value': {'string': text}}

def field_map(**values):
    items = []
    for key, value in values.items():
        token = literal(value) if isinstance(value, str) else text_with('', value)
        items.append({'WFItemType': 0, 'WFKey': literal(key), 'WFValue': token})
    return {'WFSerializationType': 'WFDictionaryFieldValue',
            'Value': {'WFDictionaryFieldValueItems': items}}

def lookup(link, page):
    reply = action('downloadurl', WFURL=SERVICE + '/api/ajaxSearch', WFHTTPMethod='POST',
                   WFHTTPBodyType='Form', WFFormValues=field_map(q=link, cursor='0', page=page, lang='en'),
                   WFHTTPHeaders=field_map(**{
                       'Origin': SERVICE, 'Referer': SERVICE + '/en/download-tiktok-photos',
                       'X-Requested-With': 'XMLHttpRequest', 'Accept': '*/*',
                       'User-Agent': 'Mozilla/5.0',
                   }))
    return getkey(action('detect.dictionary', WFInput=reply), 'data')

def match(value, pattern):
    return action('text.match', text=value, WFMatchTextPattern=pattern, WFMatchTextCaseSensitive=True)

def first_item(value):
    return action('getitemfromlist', WFInput=value, WFItemSpecifier='First Item')

def menu(prompt, options):
    group = uid()
    action('choosefrommenu', WFMenuPrompt=prompt, WFMenuItems=options,
           GroupingIdentifier=group, WFControlFlowMode=0)
    return group

def menu_item(group, title):
    action('choosefrommenu', WFMenuItemTitle=title, GroupingIdentifier=group, WFControlFlowMode=1)

def end_menu(group):
    action('choosefrommenu', GroupingIdentifier=group, WFControlFlowMode=2)

def update_pattern(name, installed_revision):
    """Match a newer revision using plain text, without iOS number coercion."""
    current = str(installed_revision)
    alternatives = [rf'[1-9][0-9]{{{len(current)},}}']
    for idx, char in enumerate(current):
        low = int(char) + 1
        if low <= 9:
            digit = str(low) if low == 9 else f'[{low}-9]'
            remaining = len(current) - idx - 1
            tail = rf'[0-9]{{{remaining}}}' if remaining else ''
            alternatives.append(f'{current[:idx]}{digit}{tail}')
    return rf'(?m)^{re.escape(name)}\|(?:{"|".join(alternatives)})\|[0-9]+(?:\.[0-9]+){{1,2}}[ \t]*\r?$'

def check_for_update(name, installed_revision):
    # Save the user's result before checking the network.
    raw = action('downloadurl', WFURL=VERSION_URL, WFHTTPMethod='GET',
                 WFHTTPHeaders=field_map(**{'Cache-Control': 'no-cache', 'Accept': 'text/plain'}))
    newer = start_if(match(raw, update_pattern(name, installed_revision)))
    choices = ['⬇️ Abrir atualização', 'Agora não']
    group = menu(f'💙 {name} tem uma nova versão', choices)
    menu_item(group, choices[0])
    url = f'https://github.com/{REPOSITORY}/blob/main/shortcuts/{name}.shortcut'
    target = action('url', WFURLActionURL=[url], **{'Show-WFURLActionURL': True})
    action('openurl', WFInput=target)
    menu_item(group, choices[1])
    action('nothing')
    end_menu(group)
    end_if(newer)

def media_from_match(value):
    href = action('text.match.getgroup', matches=value, WFGroupIndex='1', WFGetGroupType='Group At Index')
    url = action('text.replace', WFInput=text_with('', href), WFReplaceTextFind='&amp;',
                 WFReplaceTextReplace='&', WFReplaceTextRegularExpression=False)
    return action('downloadurl', WFURL=url, WFHTTPMethod='GET',
                  WFHTTPHeaders=field_map(Referer=SERVICE + '/', **{'User-Agent': 'Mozilla/5.0'}))

def save_video(link):
    reply = action('downloadurl', WFURL='https://api.tikmate.app/api/lookup',
                   WFHTTPMethod='POST', WFHTTPBodyType='Form', WFFormValues=field_map(url=link),
                   WFHTTPHeaders=field_map(**{'User-Agent': 'Mozilla/5.0'}))
    metadata = action('detect.dictionary', WFInput=reply)
    post_id = getkey(metadata, 'id')
    require(post_id, '🔹 O TikMate não encontrou o vídeo. Confira se é um vídeo público do TikTok.')
    quality = ['💎 Melhor qualidade disponível', '🔹 Compatível com Fotos']
    group = menu('💙 Como quer salvar o vídeo?', quality)
    for index, label in enumerate(quality):
        menu_item(group, label)
        if index == 0:
            setvar('Link de vídeo', getkey(metadata, 'hd_token'))
            fallback = start_if(variable('Link de vídeo'), 101)
            setvar('Link de vídeo', getkey(metadata, 'token'))
            end_if(fallback)
            token = variable('Link de vídeo')
        else:
            token = getkey(metadata, 'token')
        require(token, '🔹 O TikMate não retornou o arquivo nesta qualidade.')
        video = action('downloadurl', WFURL=video_download_url(token, post_id), WFHTTPMethod='GET')
        if index == 1:
            video = action('encodemedia', WFMedia=video, WFMediaAudioOnly=False,
                           WFMediaSize='1920×1080', WFMediaCustomSpeed='Normal')
        action('savetocameraroll', WFInput=video)
        action('notification', WFNotificationActionTitle='💙 vTiktok • Venoy Studio',
               WFNotificationActionBody='🔹 Vídeo salvo em Fotos.', WFNotificationActionSound=False)
    end_menu(group)

def vtiktok():
    action('comment', WFCommentActionText=(
        f"vTiktok {CATALOG['vTiktok']['version']} 💙\n" + CREDITS + '\n\n'
        'Vídeo sem marca-d’água, MP3 e fotos de carrossel. '
        'O link da publicação é enviado ao TikMate para vídeo ou ao SaveTik para MP3 e fotos.'))
    options = ['🎬 Vídeo sem marca-d’água', '🎧 Áudio MP3', '🖼️ Fotos do carrossel', '💙 Sobre a Venoy Studio']
    group = menu('💙 vTiktok • Venoy Studio', options)
    for index, title in enumerate(options[:3]):
        menu_item(group, title)
        setvar('Link recebido', ref({'Type': 'ExtensionInput'}))
        g = start_if(variable('Link recebido'), 101)
        prompt = action('ask', WFAskActionPrompt='Cole o link do TikTok', WFInputType='Text')
        setvar('Link recebido', prompt)
        end_if(g)
        links = match(variable('Link recebido'),
                      r'(?i)https://(?:(?:www\.|m\.)?tiktok\.com/(?:@[\w.\-]+/(?:video|photo)/\d+|t/[\w-]+/?)|(?:vm|vt)\.tiktok\.com/[\w-]+/?)')
        require(links, 'Compartilhe um link de vídeo ou de carrossel do TikTok, ou cole o endereço completo.')
        link = first_item(links)
        if index == 0:
            save_video(link)
            continue
        result = lookup(link, '1' if index == 2 else '0')
        if index == 1:
            setvar('Página de áudio', result)
            retry = start_if(variable('Página de áudio'), 101)
            setvar('Página de áudio', lookup(link, '1'))
            end_if(retry)
            result = variable('Página de áudio')
        require(result, 'O SaveTik não conseguiu ler esta publicação. Confira se ela está pública e tente com o link completo do TikTok.')
        matches = match(result, PATTERNS[index])
        require(matches, ['O serviço não encontrou um vídeo sem marca-d’água nesta publicação.',
                          'O serviço não encontrou MP3 nesta publicação.',
                          'O serviço não encontrou fotos neste link. Use o link de um carrossel.'][index])
        if index == 2:
            repeat = uid()
            action('repeat.each', WFInput=matches, GroupingIdentifier=repeat, WFControlFlowMode=0)
            image = media_from_match(variable('Repeat Item'))
            action('savetocameraroll', WFInput=image)
            action('repeat.each', GroupingIdentifier=repeat, WFControlFlowMode=2)
        elif index == 1:
            media = media_from_match(first_item(matches))
            encoded_audio = action('base64encode', WFInput=media, WFEncodeMode='Encode', WFBase64LineBreakMode='None')
            require(match(encoded_audio, r'^(?:SUQz|//[I-Po-v]|/\+[I-P])'),
                    'O serviço não retornou um arquivo MP3 válido. Tente baixar novamente.')
            named = action('setitemname', WFInput=media, WFName='vTiktok-audio.mp3', WFDontIncludeFileExtension=False)
            action('documentpicker.save', WFInput=named, WFAskWhereToSave=True, WFSaveFileOverwrite=False)
        action('notification', WFNotificationActionTitle='💙 vTiktok • Venoy Studio',
               WFNotificationActionBody='🔹 Download concluído.', WFNotificationActionSound=False)
    menu_item(group, options[-1])
    about = menu(CREDITS, ['🔹 Abrir Instagram', '🌐 Abrir site', 'Fechar'])
    for label, url in [('🔹 Abrir Instagram', 'https://www.instagram.com/venoystudio/'),
                       ('🌐 Abrir site', 'https://venoystudio.online/')]:
        menu_item(about, label)
        action('openurl', WFInput=action('url', WFURLActionURL=[url], **{'Show-WFURLActionURL': True}))
    menu_item(about, 'Fechar')
    action('nothing')
    end_menu(about)
    end_menu(group)

SHORTCUT_INPUT = ref({'Type': 'ExtensionInput'})
IMAGE_TYPE = 'WFImageContentItem'
MEDIA_TYPE = 'WFAVAssetContentItem'
PDF_TYPE = 'WFPDFContentItem'

def from_share_or_picker(multiple):
    setvar('Conteúdo', SHORTCUT_INPUT)
    missing = start_if(variable('Conteúdo'), 101)
    setvar('Conteúdo', action('selectphoto', WFSelectMultiplePhotos=multiple))
    end_if(missing)
    require(variable('Conteúdo'), 'Selecione um arquivo para continuar.')
    return variable('Conteúdo')

def save_file(content, name):
    named = action('setitemname', WFInput=content, WFName=name, WFDontIncludeFileExtension=False)
    action('documentpicker.save', WFInput=named, WFAskWhereToSave=True, WFSaveFileOverwrite=False)

def image_menu(content, name):
    labels = ['🔹 Salvar em Fotos', '📁 Salvar em Arquivos', '🔗 Compartilhar']
    group = menu('💙 Onde quer salvar?', labels)
    menu_item(group, labels[0])
    action('savetocameraroll', WFInput=content)
    menu_item(group, labels[1])
    save_file(content, name)
    menu_item(group, labels[2])
    action('share', WFInput=content)
    end_menu(group)

def vresize():
    images = action('detect.images', WFInput=from_share_or_picker(True))
    require(images, 'Escolha uma ou mais imagens.')
    options = ['800 px • compacto', '1080 px • redes sociais', '1920 px • tamanho maior']
    group = menu('💙 Tamanho do lado mais longo', options)
    for title, size in zip(options, ['800', '1080', '1920']):
        menu_item(group, title)
        repeat = uid()
        action('repeat.each', WFInput=images, GroupingIdentifier=repeat, WFControlFlowMode=0)
        resized = action('image.resize', WFImage=variable('Repeat Item'),
                         WFImageResizeLength=size, WFImageResizeKey='Longest Edge')
        action('savetocameraroll', WFInput=resized)
        action('repeat.each', GroupingIdentifier=repeat, WFControlFlowMode=2)
    end_menu(group)

def make_gif(input_item, delay):
    return action('makegif', WFInput=input_item, WFMakeGIFActionDelayTime=delay,
                  WFMakeGIFActionAutoSize=True, WFMakeGIFActionLoopEnabled=True)

def vframe():
    selected = from_share_or_picker(False)
    first = first_item(selected)
    trimmed = action('trimvideo', WFInputMedia=first)
    require(trimmed, 'Selecione um trecho de vídeo para criar o GIF.')
    image_menu(make_gif(trimmed, '0.12'), 'vFrame.gif')

def vgif():
    images = action('detect.images', WFInput=from_share_or_picker(True))
    require(images, 'Selecione imagens para criar um GIF.')
    labels = ['⚡ Rápido', '🔹 Normal', '🐢 Lento']
    group = menu('💙 Velocidade entre as imagens', labels)
    for label, delay in zip(labels, ['0.12', '0.30', '0.65']):
        menu_item(group, label)
        image_menu(make_gif(images, delay), 'vGIF.gif')
    end_menu(group)

def vpdf():
    selected = from_share_or_picker(True)
    pdf = action('makepdf', WFInput=selected, WFPDFIncludeMargin=False,
                 WFPDFDocumentMergeBehavior='Append')
    save_file(pdf, 'vPDF.pdf')

def tone_wav():
    rate = 8000
    buffer = io.BytesIO()
    frames = []
    for step in range(rate * 6):
        t = step / rate
        pulse = t % 1
        if pulse < 0.75:
            ramp = min(1, pulse / 0.04, (0.75 - pulse) / 0.06)
            value = int(32767 * 0.18 * ramp * math.sin(2 * math.pi * (160 * t + 0.4 * math.sin(2 * math.pi * t))))
        else:
            value = 0
        frames.append(struct.pack('<h', value))
    with wave.open(buffer, 'wb') as wav:
        wav.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        wav.writeframes(b''.join(frames))
    return base64.b64encode(buffer.getvalue()).decode('ascii')

def vwater():
    labels = ['🔊 Tocar pulsos por 6 segundos', '💧 Ver orientação da Apple', 'Fechar']
    group = menu('💙 vWaterEject • tom experimental para o alto-falante', labels)
    menu_item(group, labels[0])
    content = action('gettext', WFTextActionText=tone_wav())
    decoded = action('base64encode', WFInput=content, WFEncodeMode='Decode')
    audio = action('setitemname', WFInput=decoded, WFName='vWaterEject.wav', WFDontIncludeFileExtension=False)
    action('playsound', WFInput=audio)
    menu_item(group, labels[1])
    guide = action('url', WFURLActionURL=['https://support.apple.com/pt-br/102643'],
                   **{'Show-WFURLActionURL': True})
    action('openurl', WFInput=guide)
    menu_item(group, labels[2])
    action('nothing')
    end_menu(group)

def vdice():
    labels = ['D6 • clássico', 'D12 • aventura', 'D20 • RPG', 'D100 • porcentagem']
    group = menu('🎲 Escolha um dado', labels)
    for label, sides in zip(labels, [6, 12, 20, 100]):
        menu_item(group, label)
        value = action('number.random', WFRandomNumberMinimum=1, WFRandomNumberMaximum=sides)
        action('showresult', Text=text_with('🎲 Resultado: ', value))
    end_menu(group)

def vcoin():
    faces = action('list', WFItems=[
        {'WFItemType': 0, 'WFValue': literal(face)} for face in ['🪙 Cara', '💙 Coroa']
    ])
    action('showresult', Text=text_with('', action('getitemfromlist', WFInput=faces, WFItemSpecifier='Random Item')))

def vqr():
    setvar('Texto', SHORTCUT_INPUT)
    missing = start_if(variable('Texto'), 101)
    setvar('Texto', action('ask', WFInputType='Text', WFAskActionPrompt='Digite ou cole um texto ou link'))
    end_if(missing)
    require(variable('Texto'), 'Informe o conteúdo do QR Code.')
    code = action('generatebarcode', WFText=text_with('', variable('Texto')), WFQRErrorCorrectionLevel='Medium')
    image_menu(code, 'vQR.png')

def vocr():
    selected = first_item(from_share_or_picker(False))
    result = action('extracttextfromimage', WFImage=selected)
    require(result, 'Nenhum texto foi encontrado na imagem.')
    labels = ['📋 Copiar texto', '👀 Ler texto', '🔗 Compartilhar texto']
    group = menu('💙 Texto reconhecido', labels)
    menu_item(group, labels[0])
    action('setclipboard', WFInput=result, WFLocalOnly=True)
    action('notification', WFNotificationActionTitle='💙 vOCR', WFNotificationActionBody='Texto copiado.')
    menu_item(group, labels[1])
    action('showresult', Text=text_with('', result))
    menu_item(group, labels[2])
    action('share', WFInput=result)
    end_menu(group)

def vcollage():
    images = action('detect.images', WFInput=from_share_or_picker(True))
    require(images, 'Selecione as fotos para a colagem.')
    labels = ['🔹 Grade', '⬇️ Faixa vertical']
    group = menu('💙 Layout da colagem', labels)
    for label, mode in zip(labels, ['In a Grid', 'Vertically']):
        menu_item(group, label)
        collage = action('image.combine', WFInput=images, WFImageCombineMode=mode, WFImageCombineSpacing=12)
        image_menu(collage, 'vCollage.png')
    end_menu(group)

INSTAGRAM = 'https://www.instagram.com/'
INSTAGRAM_LINK = (
    r'(?i)https://(?:www\.|m\.)?instagram\.com/'
    r'(?:[a-z0-9_.]+/)?((?:reels?|p|tv)/[a-z0-9_-]+)(?=[/?#\s<>"’”]|$)'
)
INSTAGRAM_VIDEO = (
    r'(?i)"video_url"\s*:\s*"'
    r'(https://(?:[a-z0-9-]+\.)*(?:cdninstagram\.com|fbcdn\.net)'
    r'/[^"<>\s\\]+?\.mp4(?:\?[^"<>\s\\]+)?)"'
)
INSTAGRAM_ESCAPES = (
    (r'\\+/', '/'),
    (r'\\+"', '"'),
    (r'(?i)\\+u0026|&amp;', '&'),
    (r'(?i)\\+u0025', '%'),
    (r'(?i)\\+u003d|&#61;', '='),
)

def replace_text(value, pattern, replacement):
    return action('text.replace', WFInput=text_with('', value),
                  WFReplaceTextFind=pattern, WFReplaceTextReplace=replacement,
                  WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)

def first_group(matches):
    return action('text.match.getgroup', matches=first_item(matches), WFGroupIndex='1',
                  WFGetGroupType='Group At Index')

def vinsta():
    setvar('Link do Instagram', SHORTCUT_INPUT)
    missing = start_if(variable('Link do Instagram'), 101)
    setvar('Link do Instagram', action('ask', WFInputType='Text', WFAskActionPrompt='Cole o link do vídeo ou Reel'))
    end_if(missing)
    links = match(variable('Link do Instagram'), INSTAGRAM_LINK)
    require(links, 'Compartilhe ou cole um link direto de um Reel ou de uma publicação do Instagram.')
    path = replace_text(first_group(links), r'(?i)^reels/', 'reel/')
    page = action('downloadurl', WFURL=text_with(INSTAGRAM, path, '/embed/'), WFHTTPMethod='GET',
                  WFHTTPHeaders=field_map(**{'User-Agent': 'Mozilla/5.0', 'Referer': INSTAGRAM}))
    # Preserve the HTML source as text so the embedded media URL remains visible to Match Text.
    source = action('setitemname', WFInput=page, WFName='vInsta-fonte.txt', WFDontIncludeFileExtension=False)
    for pattern, replacement in INSTAGRAM_ESCAPES:
        source = replace_text(source, pattern, replacement)
    candidates = match(source, INSTAGRAM_VIDEO)
    require(candidates, 'O Instagram não disponibilizou um vídeo nesta página pública. Confira se o link abre sem login e se a publicação permite incorporação.')
    video = action('downloadurl', WFURL=first_group(candidates), WFHTTPMethod='GET',
                   WFHTTPHeaders=field_map(**{'User-Agent': 'Mozilla/5.0', 'Referer': INSTAGRAM}))
    labels = ['🎬 Salvar em Fotos', '📁 Salvar em Arquivos']
    group = menu('💙 Onde quer salvar o vídeo?', labels)
    menu_item(group, labels[0])
    action('savetocameraroll', WFInput=video)
    menu_item(group, labels[1])
    save_file(video, 'vInsta.mp4')
    end_menu(group)

COLLECTION = {
    'vTiktok': (vtiktok, ['WFURLContentItem', 'WFStringContentItem'], 'Mídia do TikTok'),
    'vInsta': (vinsta, ['WFURLContentItem', 'WFStringContentItem'], 'Reels e vídeos públicos do Instagram'),
    'vResize': (vresize, [IMAGE_TYPE], 'Redimensionar fotos em lote'),
    'vFrame': (vframe, [MEDIA_TYPE], 'Recortar vídeo e criar GIF'),
    'vPDF': (vpdf, [IMAGE_TYPE, PDF_TYPE], 'Montar um PDF'),
    'vGIF': (vgif, [IMAGE_TYPE], 'Animar uma sequência de fotos'),
    'vWaterEject': (vwater, [], 'Tom experimental e guia da Apple'),
    'vDice': (vdice, [], 'Rolar dados para jogos'),
    'vCoin': (vcoin, [], 'Cara ou coroa'),
    'vQR': (vqr, ['WFURLContentItem', 'WFStringContentItem'], 'Criar QR Code'),
    'vOCR': (vocr, [IMAGE_TYPE], 'Copiar texto de uma imagem'),
    'vCollage': (vcollage, [IMAGE_TYPE], 'Montar colagem de fotos'),
}

def build(name):
    global current_name
    current_name = name
    actions.clear()
    create, types, description = COLLECTION[name]
    release = CATALOG[name]
    if name != 'vTiktok':
        action('comment', WFCommentActionText=f"{name} {release['version']} 💙\n{description}\n\n{CREDITS}")
    create()
    check_for_update(name, release['revision'])
    workflow = {
        'WFWorkflowName': name,
        'WFWorkflowActions': actions,
        'WFWorkflowClientVersion': '3036.0.4.2',
        'WFWorkflowMinimumClientVersion': 900,
        'WFWorkflowMinimumClientVersionString': '900',
        'WFWorkflowIcon': {'WFWorkflowIconStartColor': 946986751, 'WFWorkflowIconGlyphNumber': 59771},
        'WFWorkflowInputContentItemClasses': types,
        'WFWorkflowOutputContentItemClasses': [],
        'WFWorkflowTypes': ['ActionExtension'] if types else [],
        'WFWorkflowImportQuestions': [],
        'WFQuickActionSurfaces': [],
        'WFWorkflowHasShortcutInputVariables': bool(types),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / f'{name}.shortcut').write_bytes(plistlib.dumps(workflow, fmt=plistlib.FMT_BINARY))
    print(f'{name}: {len(actions)} ações')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Gerar a coleção de atalhos da Venoy Studio.')
    parser.add_argument('names', nargs='*', metavar='atalho')
    for name in parser.parse_args().names or COLLECTION:
        if name not in COLLECTION:
            parser.error(f'Atalho desconhecido: {name}')
        build(name)
    lines = []
    for name in COLLECTION:
        release = CATALOG[name]
        revision, version = release['revision'], release['version']
        if type(revision) is not int or revision < 1 or not re.fullmatch(r'[0-9]+(?:\.[0-9]+){1,2}', version):
            parser.error(f'Versão inválida no catálogo: {name}')
        lines.append(f'{name}|{revision}|{version}')
    (OUT.parent / 'updates.txt').write_bytes(('\n'.join(lines) + '\n').encode('ascii'))
