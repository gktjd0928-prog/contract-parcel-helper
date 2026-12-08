"""웹 버전(PC에서 index.html을 더블클릭해 여는 버전) 만들기

  python scripts/build_web.py            # dist/contract-parcel-helper-web-<버전>.zip

- www 폴더를 그대로 담고, 파일로 열 때 브라우저가 막는 지침 PDF 읽기를 위해
  guide-data.js(PDF를 base64 글자로 바꾼 것)를 함께 넣는다.
- 고객·견적 데이터는 그 PC의 브라우저에만 저장된다.
"""
import base64
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WWW = os.path.join(ROOT, 'www')
DIST = os.path.join(ROOT, 'dist')
FOLDER = 'contract-parcel-helper-web'   # 압축 해제 프로그램에 따라 한글 이름이 깨질 수 있어 영문

GUIDE = """계약소포 도우미 — 웹 버전

1. 이 압축 파일을 원하는 곳에 풀어 주세요.
2. '{folder}' 폴더 안의 index.html 을 크롬 또는 엣지로 엽니다. (더블클릭)
   - 바탕화면에 바로가기를 만들어 두면 편합니다.
3. 고객·견적·담당자 정보는 이 PC의 브라우저 안에만 저장됩니다.
   다른 기기로 옮기려면 [설정 → 백업]의 내보내기/가져오기를 쓰세요.

웹 버전에서 다른 점
- 공정위 통신판매사업자 자동 받기는 휴대폰 앱에서만 됩니다.
  (웹 버전은 [다른 지역 CSV]로 직접 불러오기 가능)
- 문자 보내기·그림 공유는 제안서 그림(JPG)을 내려받는 방식으로 동작합니다.
- 새 버전은 GitHub 릴리스에서 새 웹 버전 zip을 받아 바꿔 쓰면 됩니다.

버전 {version}
"""


def main(version=None):
    if not version:
        src = open(os.path.join(WWW, 'version.js'), encoding='utf-8').read()
        version = re.search(r"APP_VERSION = '([^']+)'", src).group(1)
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, f'contract-parcel-helper-web-{version}.zip')
    pdf = open(os.path.join(WWW, 'guide.pdf'), 'rb').read()
    guide_js = ('// 웹 버전 전용: 파일로 열 때 지침 PDF를 읽기 위한 데이터 (build_web.py가 만듦)\n'
                'window.GUIDE_PDF_B64 = "' + base64.b64encode(pdf).decode() + '";\n')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(WWW):
            for name in sorted(files):
                full = os.path.join(base, name)
                rel = os.path.relpath(full, WWW).replace(os.sep, '/')
                z.write(full, f'{FOLDER}/{rel}')
        z.writestr(f'{FOLDER}/guide-data.js', guide_js)
        z.writestr('README.txt', GUIDE.format(folder=FOLDER, version=version))
    print(f'웹 버전: {out} ({os.path.getsize(out) // 1024}KB)')
    return out


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
