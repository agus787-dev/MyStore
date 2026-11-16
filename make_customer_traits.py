"""One-time manual persona estimates from approved Section 3 references.

Every estimate is an assumption, not measured customer behavior. The table
below was written after reviewing each food description with job/household
context. It makes no age- or sex-based decisions and makes no model/API calls.
"""
import csv
from statistics import mean

from config import ROOT

TARGET_MEAN = 1.0  # Confirmed assumed normalized mean.
TRAIT_MIN, TRAIT_MAX = 0.0, 2.0  # Confirmed assumed range.
# number | assumed original estimate | confidence | exact food-description quote
ESTIMATES = """1|1|medium|새로운 맛집을 찾아
2|1|medium|일주일에 서너 번은
3|1|medium|일주일에 한 번 정도는 좋아하는 분식집
4|1.5|high|간단한 끼니로는 분식집의 김밥과 떡볶이
5|0.5|medium|고기보다는 나물 비빔밥이나 청국장
6|1|medium|주 5일 이상 외식을
7|0.5|high|평소에는 집에서 부모님이 차려주신 한식을
8|0.5|high|평소에는 조부모님과 함께 정성껏 차린 집밥
9|1|medium|일주일에 한 번 정도 맘스터치에서 싸이버거
10|1.5|medium|일주일에 5일 이상을 밖에서 해결
11|1.5|high|주말마다 진주 시내에 새로 생긴 수제 버거
12|1|medium|일주일에 한 번 정도는 늦은 밤 치킨
13|0.5|high|2주에 한 번 정도 남편과 함께 고기 없는
14|0.5|high|평소에는 알뜰하게 집밥을
15|1.5|medium|매콤한 떡볶이가 포함된 분식 세트
16|0.5|high|일주일에 한 번 정도 정갈한 나물 비빔밥
17|1|medium|주 2~3회 외식을
18|1|medium|일주일에 대여섯 번이나 외식을
19|1|low|퇴근길 단골 고깃집
20|1|medium|고기류보다는 정갈한 나물 반찬
21|1.5|high|일주일에 두세 번은 반드시
22|0.5|high|2주에 한 번 정도 외식을
23|1.5|medium|일주일에 여러 번 배달 앱으로
24|1|medium|배달 앱으로 간편하게 식사를
25|0.5|high|일주일에 한 번 정도 정갈한 나물 반찬
26|1.5|high|패스트푸드로 빠르게 끼니를 해결
27|1.5|medium|일주일에 대여섯 번은 집 밖에서
28|1.5|medium|오래된 분식집에서 매콤한 떡볶이와 튀김
29|1.5|medium|주 4회 이상
30|1|medium|바삭한 후라이드 치킨을 시켜 먹으며
31|1|medium|주 3회 정도 외식을
32|0.5|medium|자극적인 메뉴 대신 재료 본연의 맛
33|1.5|medium|일주일에 대여섯 번은 외부에서 식사를
34|0.5|medium|주 1회 외식을
35|1|medium|일주일에 한 번 배달 치킨
36|1|medium|수제 버거와 피자로 끼니를 해결
37|0.5|high|2주에 한 번 정도 외식을
38|0.5|medium|일주일에 한 번 외식을
39|1|medium|새로운 식재료를 경험하는 것에 거리낌이
40|1.5|high|피곤한 날에는 편의점 도시락으로 끼니를
41|0.5|high|어머니가 해주시는 집밥의 편안함
42|0.5|high|2주에 한 번쯤
43|1|medium|일주일에 한 번은 반드시 배달 앱으로
44|0.5|medium|2주에 한 번 정도는 배달 앱으로
45|0.5|high|한 달에 한 번은 단골 식당
46|1|medium|바삭한 후라이드 치킨을 주문해
47|1|medium|배달 음식은 주로 금요일 밤에
48|0.5|medium|일주일에 한 번 외식 메뉴
49|0.5|high|평소에는 부모님이 차려주신 집밥
50|0.5|high|외식을 2주에 한 번 정도로 제한
51|1|medium|도미노 피자나 맘스터치 버거
52|1|medium|주 2~3회 정도 퇴근길
53|0.5|high|평소에는 군 식당의 식단에 적응
54|1.5|medium|수제 버거로 끼니를 해결
55|1|medium|주 2~3회 정도 외식을
56|0.5|medium|2주에 한 번
57|1|medium|가끔은 자극적인 버거킹의 와퍼
58|1.5|medium|도미노피자나 맘스터치 버거로 가볍게
59|1.5|medium|주 5일 이상 식당을
60|0.5|high|배달 음식은 한 달에 단 한 번
61|1|medium|일주일에 두세 번
62|1.5|high|바쁜 날에는 맘스터치 버거로 끼니를
63|1.5|medium|주 5회 이상 외식을
64|1|medium|아이들이 좋아하는 치즈가 듬뿍 들어간 피자와 버거
65|0.5|high|한 달에 한 번 정도
66|1.5|high|집에서는 요리하기보다 밖에서 편하게 식사
67|1|medium|피자나 햄버거를 시켜 먹으며
68|1|medium|단골 분식집에서 야채김밥과 매콤한 떡볶이
69|0.5|medium|자극적이지 않은 일식 덮밥이나 샐러드
70|1|medium|짭조름한 페퍼로니 피자나 두툼한 수제 버거
71|1|low|가족들과 함께 삼겹살집에서
72|1|medium|음식의 완성도를 꼼꼼하게 따지며
73|1.5|high|피자나 두툼한 수제 버거를 자주
74|1|medium|주말이면 집에서 햄버거 세트를 배달
75|1.5|high|미국식 패스트푸드로 허기를
76|2|high|새로운 퓨전 버거 메뉴가 나오면 반드시
77|1.5|medium|일주일에 서너 번은
78|1.5|high|주 5회 이상 밖에서 식사를
79|1|medium|일주일에 한 번 정도는 배달 앱으로 간편하게
80|0.5|high|소박한 집밥을 먹는 시간이 가장 편안
81|1.5|medium|일주일에 두세 번 정도 고깃집이나 피자, 버거
82|1|medium|일주일에 다섯 번 정도 밖에서
83|1|medium|일주일에 두세 번은 단골 한식당
84|1.5|high|간단하게 한 끼를 때울 때는 분식집
85|1|medium|맘스터치 같은 패스트푸드점
86|1|low|담백한 한식을 먹으며 소박한 식사
87|1|medium|일주일에 한 번 배달 앱으로 맘스터치 버거
88|1|medium|주말이면 친구들과 맘스터치에 모여
89|0.5|medium|샐러드나 샌드위치를 시켜 먹으며 건강
90|1|medium|작은 수제 버거집
91|0.5|high|외식 횟수는 적은 편
92|1|medium|일주일에 두세 번씩 배달 앱으로
93|0.5|medium|담백한 한식을 즐겨 먹으며
94|1|medium|주 1회 배달 음식을 시키는 날
95|1|medium|떡볶이와 김밥을 포장해와
96|1.5|medium|일주일의 절반 이상을 밖에서
97|1|low|고깃집보다는 정갈한 나물 비빔밥
98|1|medium|가끔 육즙 가득한 수제 버거
99|2|high|주 3회 정도 도미노피자의 페퍼로니 피자나 맘스터치 버거
100|1.5|high|주말 점심에는 맘스터치 버거로 간단히 끼니를"""


def main():
    with (ROOT / "data/personas.csv").open(encoding="utf-8-sig") as stream:
        personas = list(csv.DictReader(stream))
    estimates = [line.split("|", 3) for line in ESTIMATES.splitlines()]
    assert len(estimates) == len(personas)
    originals = [float(row[1]) for row in estimates]
    original_mean = mean(originals)
    adjusted = [value / original_mean for value in originals]
    if min(adjusted) < TRAIT_MIN or max(adjusted) > TRAIT_MAX:
        deviations = [value - original_mean for value in originals]
        factor = min((TRAIT_MAX - TARGET_MEAN) / max(deviations),
                     (TARGET_MEAN - TRAIT_MIN) / -min(deviations))
        adjusted = [TARGET_MEAN + factor * value for value in deviations]
    output = []
    for persona, estimate, value in zip(personas, estimates, adjusted):
        number, original, confidence, evidence = estimate
        assert evidence in persona["culinary_persona"], (number, evidence)
        output.append({"number": number, "uuid": persona["uuid"], "visit_tendency": value,
                       "visit_tendency_original": original, "visit_tendency_adjusted": value,
                       "evidence_field": "culinary_persona", "evidence": evidence,
                       "confidence": confidence, "assumption": "manual estimate; not observed behavior",
                       "adjustment_reason": "normalize group mean to confirmed target; preserve relative ordering"})
    with (ROOT / "data/customer_traits.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=output[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(f"Estimated {len(output)} personas; original mean {original_mean}; adjusted mean {mean(adjusted)}; range {min(adjusted)}–{max(adjusted)}")


if __name__ == "__main__":
    main()
