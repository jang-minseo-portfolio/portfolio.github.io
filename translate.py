#!/usr/bin/env python3
"""data.js 의 ko(한국어) 칸만 채우고 이 파일을 실행하면, 비어 있는 ja·en 칸을 자동 번역해서 채웁니다.
이미 입력된 칸은 건드리지 않습니다.
  python3 translate.py                  → MyMemory 무료 번역(키 불필요, 품질 보통)
  DEEPL_KEY=키 python3 translate.py     → DeepL API 사용(품질 좋음, 무료 키 발급 가능)
번역 후에는 일본어·영어 문장을 꼭 직접 확인하세요."""
import json, os, re, urllib.parse, urllib.request
P = "data.js"
m = re.match(r"\s*window\.SITE\s*=\s*(.*?);?\s*$", open(P, encoding="utf-8").read(), re.S)
data = json.loads(m.group(1))
KEY = os.environ.get("DEEPL_KEY")
def tr(text, to):
    if KEY:
        host = "api-free.deepl.com" if KEY.endswith(":fx") else "api.deepl.com"
        body = urllib.parse.urlencode({"text": text, "source_lang": "KO", "target_lang": {"ja": "JA", "en": "EN-US"}[to]}).encode()
        req = urllib.request.Request(f"https://{host}/v2/translate", body, {"Authorization": "DeepL-Auth-Key " + KEY})
        return json.load(urllib.request.urlopen(req))["translations"][0]["text"]
    url = "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({"q": text, "langpair": "ko|" + to})
    return json.load(urllib.request.urlopen(url))["responseData"]["translatedText"]
n = 0
def walk(o):
    global n
    if isinstance(o, dict):
        if isinstance(o.get("ko"), str) and o["ko"].strip():
            for to in ("ja", "en"):
                if not o.get(to, "").strip():
                    o[to] = tr(o["ko"], to); n += 1
        else:
            for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(data)
open(P, "w", encoding="utf-8").write("window.SITE = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
print(f"{n}개 칸을 번역했습니다. 일본어·영어 문장을 확인하세요.")
