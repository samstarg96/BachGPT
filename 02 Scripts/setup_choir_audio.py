from pathlib import Path
import hashlib
import json
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parent.parent
RESOURCES = ROOT / '01 Input' / 'Audio resources'


def download(url, path):
    request = urllib.request.Request(url, headers={'User-Agent': 'BachGPT audio setup'})
    with urllib.request.urlopen(request, timeout=60) as response:
        contents = response.read()
    path.write_bytes(contents)
    return contents


def setup_choir_audio():
    RESOURCES.mkdir(parents=True, exist_ok=True)

    # portable renderer so no system installation is needed
    archive = RESOURCES / 'fluidsynth-v2.6.2-win10-x64-cpp11.zip'
    renderer_url = 'https://github.com/FluidSynth/fluidsynth/releases/download/v2.6.2/fluidsynth-v2.6.2-win10-x64-cpp11.zip'
    expected = '808295345d43c9c428f3fa87d29fbf97a9926f356df95559ff2689f3bd4072d7'
    if not archive.exists():
        print('downloading the audio renderer', flush=True)
        download(renderer_url, archive)
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected, 'renderer download does not match its published checksum'

    folder = RESOURCES / 'FluidSynth'
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as package:
        for entry in package.infolist():
            target = (folder / entry.filename).resolve()
            assert target.is_relative_to(folder.resolve()), 'invalid archive path'
        package.extractall(folder)

    # sampled instruments including the choir ahs preset
    soundfont = RESOURCES / 'GeneralUser-GS.sf2'
    soundfont_url = 'https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/GeneralUser-GS.sf2'
    if not soundfont.exists():
        print('downloading the sampled instruments', flush=True)
        download(soundfont_url, soundfont)
    contents = soundfont.read_bytes()
    digest = hashlib.sha1(b'blob ' + str(len(contents)).encode() + b'\0' + contents).hexdigest()
    assert digest == '298b552d2e9d1307e03e5c5c99d2c046aaed9ec3', 'soundfont download does not match the verified version'

    license_file = RESOURCES / 'GeneralUser-GS LICENSE.txt'
    if not license_file.exists():
        download('https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/main/documentation/LICENSE.txt', license_file)

    executables = list(folder.rglob('fluidsynth.exe'))
    assert len(executables) == 1, 'could not find the portable renderer'
    sources = {
        'renderer': renderer_url,
        'renderer_sha256': expected,
        'soundfont': soundfont_url,
        'soundfont_git_blob_sha1': digest,
        'soundfont_author': 'S. Christian Collins',
        'soundfont_website': 'https://schristiancollins.com/generaluser.php',
    }
    (RESOURCES / 'Sources.json').write_text(json.dumps(sources, indent=2) + '\n', encoding='utf-8')
    print(f'choir playback is ready in {RESOURCES}', flush=True)
    return executables[0], soundfont


if __name__ == '__main__':
    setup_choir_audio()
