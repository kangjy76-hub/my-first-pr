import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[2]); import tts as T
M, OUT, SID = sys.argv[1], sys.argv[3], int(sys.argv[4])
LINES = [
 "이천이십칠 년, 솔로 탈출하는 띠가 있어요.", "내 띠도 있는지, 끝까지 보세요.",
 "이천이십칠 년은 정미년, 붉은 양의 해예요.", "양과 손잡는 띠에게, 좋은 인연이 찾아와요.",
 "첫 번째, 말띠.", "양띠와 육합, 그러니까 짝꿍 관계예요.", "연애 중이라면 결혼 이야기가 나올 수 있고,", "솔로라면 오래 갈 사람을 만나요.",
 "두 번째, 돼지띠.", "날삼재 마지막 해라 걱정되셨죠?", "그런데 양띠와 삼합에 귀인까지 들어와서, 인연운은 오히려 좋아요.", "마음 열면 기회가 와요.",
 "세 번째, 닭띠.", "이천이십칠 년 귀인이 닭띠에게 와요.", "친구 소개나 모임에서 만나는 인연을 놓치지 마세요.",
 "대신 쥐띠, 소띠는 연애에서도 말 한마디 조심하세요.", "내 띠 있었나요? 댓글로 알려주세요.", "인연은 운보다, 먼저 다가가는 용기에서 시작돼요."]
os.makedirs(OUT, exist_ok=True)
tts = T.make(); info = []
for i, t in enumerate(LINES):
    x, sr = T.gen(tts, t, SID, speed=1.05, steps=10)
    # trim leading/trailing silence
    a = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, a[0] - 600): a[-1] + 1500]
    sf.write(f"{OUT}/n{i:02d}.wav", x, sr); info.append(len(x) / sr); print(i, round(len(x) / sr, 2), t)
json.dump({"sr": sr, "lens": info}, open(f"{OUT}/lens.json", "w"))
print("speech total", round(sum(info), 1))
