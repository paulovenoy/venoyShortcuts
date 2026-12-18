import argparse
import base64
import io
import plistlib
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

from build import COLLECTION, OUT

DEST = OUT.parent / 'shortcuts'

def validate(data, name):
    workflow = plistlib.loads(data)
    assert workflow['WFWorkflowName'] == name
    previous = set()
    blocks = []

    def resolve(value):
        if isinstance(value, dict):
            if value.get('Type') == 'ActionOutput':
                assert value['OutputUUID'] in previous, 'Referência a ação ausente'
            if value.get('WFSerializationType') == 'WFTextTokenString':
                token = value['Value']
                units = token['string'].encode('utf-16-le')
                attachments = token.get('attachmentsByRange', {})
                assert len(attachments) == token['string'].count('\ufffc')
                for span in attachments:
                    offset, size = map(int, span.strip('{}').split(','))
                    assert units[offset * 2:(offset + size) * 2].decode('utf-16-le') == '\ufffc'
            for item in value.values():
                resolve(item)
        elif isinstance(value, list):
            for item in value:
                resolve(item)

    for step in workflow['WFWorkflowActions']:
        kind = step['WFWorkflowActionIdentifier']
        params = step['WFWorkflowActionParameters']
        ident = params['UUID']
        assert ident not in previous
        resolve(params)
        if 'WFControlFlowMode' in params:
            mode, group = params['WFControlFlowMode'], params['GroupingIdentifier']
            if mode == 0:
                blocks.append((kind, group))
                if kind.endswith('.conditional'):
                    assert params['WFInput']['Type'] == 'Variable'
                    assert params['WFInput']['Variable']['WFSerializationType'] == 'WFTextTokenAttachment'
            else:
                assert blocks and blocks[-1] == (kind, group), 'Bloco fora de ordem'
                if mode == 2:
                    blocks.pop()
        previous.add(ident)
    assert not blocks
    if name == 'vWaterEject':
        tone = next(step['WFWorkflowActionParameters']['WFTextActionText']
                    for step in workflow['WFWorkflowActions']
                    if step['WFWorkflowActionIdentifier'].endswith('.gettext'))
        with wave.open(io.BytesIO(base64.b64decode(tone, validate=True)), 'rb') as wav:
            assert wav.getnframes() == wav.getframerate() * 6
            assert wav.getnchannels() == 1

def sign(name, method):
    source = OUT / f'{name}.shortcut'
    data = source.read_bytes()
    validate(data, name)
    if method == 'check':
        print(f'{name}: estrutura verificada', flush=True)
        return
    DEST.mkdir(exist_ok=True)
    destination = DEST / source.name
    staging = OUT / f'{name}-signed.shortcut'
    if method == 'mac':
        subprocess.run(['shortcuts', 'sign', '--mode', 'anyone',
                        '--input', str(source), '--output', str(staging)], check=True)
        signed = staging.read_bytes()
    else:
        request = urllib.request.Request('https://sign.shortcuty.app/api/v1/sign', data=data,
                                         headers={'Content-Type': 'application/octet-stream',
                                                  'X-Filename': source.name}, method='POST')
        with urllib.request.urlopen(request, timeout=55) as response:
            signed = response.read()
        staging.write_bytes(signed)
    if not signed.startswith(b'AEA1'):
        raise ValueError(f'{name}: assinatura esperada ausente')
    staging.replace(destination)
    print(f'{name}: assinado ({len(signed)} bytes)', flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Validar e assinar os atalhos gerados.')
    parser.add_argument('--method', choices=['check', 'mac', 'shortcuty'], default='check')
    parser.add_argument('names', nargs='*')
    args = parser.parse_args()
    for name in args.names or COLLECTION:
        if name not in COLLECTION:
            parser.error(f'Atalho desconhecido: {name}')
        try:
            sign(name, args.method)
        except Exception as exc:
            sys.exit(f'{name}: {exc}')
