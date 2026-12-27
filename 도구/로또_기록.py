"""로또 역대 당첨 기록 --> lotto.json (마이플래너 로또 버튼이 읽는다, 2026-12-27)

    py -3.12 -X utf8 도구/로또_기록.py      # 새 회차까지 다시 받아 lotto.json 을 새로 쓴다. 올리려면 lotto.json 을 커밋

wins = 1회부터 지금까지 1등 번호. 모양(홀짝, 낮은 수, 이어진 수, 합)을 맞추는 데 쓴다.
pop  = 번호 1~45 를 사람들이 얼마나 더 고르나(천분율). 5등 당첨자 수 / 판매액을 번호로 회귀한 값, 262회부터.
       양수 = 많이 고름, 음수 = 덜 고름. 당첨 확률과는 상관없고, 1등이 됐을 때 나눠 갖는 사람 수와 상관있다.
"""
import json, os, urllib.request
import numpy as np

URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645Info.do?srchLtEpsd=all"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lotto.json")

raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
L = sorted(json.loads(raw)["data"]["list"], key=lambda x: x["ltEpsd"])
W = [sorted(x["tm%dWnNo" % i] for i in range(1, 7)) for x in L]
assert [x["ltEpsd"] for x in L] == list(range(1, len(L) + 1)), "빠진 회차가 있음"
assert len(L) >= 1256 and all(len(set(w)) == 6 and 1 <= w[0] and w[-1] <= 45 for w in W), "번호가 이상함"

use = [i for i, x in enumerate(L) if x["ltEpsd"] >= 262 and x["wholEpsdSumNtslAmt"] > 0]
X = np.zeros((len(use), 45))
for r, i in enumerate(use):
    X[r, [v - 1 for v in W[i]]] = 1
y = np.log([L[i]["rnk5WnNope"] / (L[i]["wholEpsdSumNtslAmt"] / 1000) for i in use])
A = X - X.mean(0)
pop = np.linalg.solve(A.T @ A + 5 * np.eye(45), A.T @ (y - y.mean()))
d = L[-1]["ltRflYmd"]
json.dump({"last": len(L), "date": "%s-%s-%s" % (d[:4], d[4:6], d[6:]), "pop": [round(float(v) * 1000) for v in pop], "wins": W},
          open(OUT, "w", encoding="utf-8"), separators=(",", ":"))
print("1회 ~ %d회 (%s), %dKB" % (len(L), d, os.path.getsize(OUT) // 1024))
