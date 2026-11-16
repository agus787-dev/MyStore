"""Select columns remotely from NVIDIA's synthetic personas (CC BY 4.0).

No complete Parquet file is saved. DuckDB uses remote column/range reads.
The pinned revision, sorted identifiers and fixed seed reproduce the sample.
"""
import csv
import hashlib
import json
import random
import re
import urllib.request

import duckdb

from config import ROOT, SEED, PERSONA_COUNT, MIN_AGE, MAX_AGE

REVISION = "ada0f5b53a38bb5a30cce09358adde883c1ab63a"
SOURCE = "https://huggingface.co/datasets/nvidia/Nemotron-Personas-Korea"
PROVINCE, DISTRICT = "경상남", "경상남-진주시"
FIELDS = ("uuid", "province", "district", "age", "sex", "occupation",
          "family_type", "housing_type", "persona", "professional_persona",
          "culinary_persona", "hobbies_and_interests")
STUDENT_PATTERN = r"대학생|대학원생|재학|휴학|복학|학부생|대학 생활|대학 캠퍼스"
EXCLUDED_JOBS = r"구직|전직|은퇴|퇴직|실업"
JOBS_EN = dict(line.split("|", 1) for line in """건물 경비원|building security guard
경리 사무원|bookkeeping clerk
경영 기획 사무원|business planning clerk
경영 컨설턴트|management consultant
계기 검침원|meter reader
관세행정 사무원|customs administration clerk
광고 디자이너|advertising designer
교도관|correctional officer
교육 및 훈련 사무원|education and training clerk
국가행정 사무원|national government clerk
그 외 기계장비 설치 및 정비원|machinery installer and repairer
그 외 배관공|plumber
그 외 법률 관련 사무원|legal clerk
그 외 상점 판매원|shop salesperson
그 외 음료 제조 관련 기계 조작원|beverage production machine operator
그 외 음식 서비스 종사원|food service worker
그 외 제도사|draftsperson
금속 주입원|metal pourer
금속절곡기 조작원|metal bending machine operator
금속코팅·광택 및 래미네이팅기 조작원|metal coating and finishing machine operator
농업용 기계장비 기술 영업원|agricultural machinery technical salesperson
데이터 관리 및 운영자|data administrator
렌즈 및 프리즘 가공기 조작원|lens and prism processing machine operator
마케팅 전문가|marketing specialist
매장 정리원|store stock clerk
방송장비 설치 및 수리원|broadcast equipment installer and repairer
병무행정 사무원|military administration clerk
보육교사|childcare teacher
사무 보조원|office assistant
사회복지사|social worker
산업 안전원|industrial safety worker
상품 기획자|merchandise planner
생산관리 사무원|production management clerk
수금원|collections worker
수동 포장원|manual packer
시설 경비원|facility security guard
식품공학 기술자 및 연구원|food engineering specialist
신용카드 모집인|credit card sales representative
어업 시험원|fisheries testing technician
온라인 쇼핑 판매원|online retailer
우편집배원|postal delivery worker
유치원 교사|kindergarten teacher
육군 부사관|army noncommissioned officer
일반 간호사|nurse
일반 경찰관 및 수사관|police officer
일반 비서|secretary
일식 조리사|Japanese cuisine cook
자동차공학 기술자 및 연구원|automotive engineering specialist
자재 관리 사무원|materials management clerk
전화 상담원|telephone customer service agent
정육가공원|meat processing worker
제관기 조작원|metal fabrication machine operator
제관원|metal fabricator
주방장|head chef
지게차 운전원|forklift operator
지방행정 사무원|local government clerk
차량 도장기 조작원|vehicle painting machine operator
철도운송 관련 종사원|rail transport worker
출판 및 자료편집 사무원|publishing and editing clerk
커피 조리사|barista
토목 제도사|civil engineering draftsperson
토목시공 기술자|civil construction technician
통신망 운영 기술자 및 연구원|telecommunications network specialist
통신장비 기사|telecommunications equipment technician
특허 사무원|patent clerk
품질 관리 사무원|quality control clerk
하역 및 적재 관련 단순 종사원|loading and unloading worker
한식 조리사|Korean cuisine cook
해병대 병사|marine enlisted service member
해외 영업원|overseas salesperson
회계 사무원|accounting clerk
휠체어 리프트 설치 및 정비원|wheelchair lift installer and repairer""".splitlines())


def fetch_candidates():
    with urllib.request.urlopen(f"https://huggingface.co/api/datasets/nvidia/Nemotron-Personas-Korea/revision/{REVISION}") as response:
        metadata = json.load(response)
    urls = [f"{SOURCE}/resolve/{REVISION}/{item['rfilename']}"
            for item in metadata["siblings"] if item["rfilename"].endswith(".parquet")]
    connection = duckdb.connect(config={"extension_directory": "/private/tmp/mystore_duckdb_extensions"})
    connection.execute("INSTALL httpfs; LOAD httpfs;")
    cursor = connection.execute(
        f"SELECT {', '.join(FIELDS)} FROM read_parquet(?) "
        "WHERE age BETWEEN ? AND ? AND province = ? AND district = ? ORDER BY uuid",
        [urls, MIN_AGE, MAX_AGE, PROVINCE, DISTRICT])
    rows = [dict(zip(FIELDS, row)) for row in cursor.fetchall()]
    connection.close()
    return rows


def eligible(row):
    if row["occupation"] == "무직":
        return bool(re.search(STUDENT_PATTERN, row["persona"] + " " + row["professional_persona"]))
    return not re.search(EXCLUDED_JOBS, row["occupation"])


def save_sample(candidates):
    pool = sorted((row for row in candidates if eligible(row)), key=lambda row: row["uuid"])
    if len(pool) < PERSONA_COUNT:
        raise ValueError(f"Only {len(pool)} eligible personas; ask the user before continuing.")
    sample = random.Random(SEED).sample(pool, PERSONA_COUNT)
    for row in sample:
        job = "university student" if row["occupation"] == "무직" else JOBS_EN[row["occupation"]]
        sex = {"남자": "man", "여자": "woman"}[row["sex"]]
        article = "an" if job[0] in "aeiou" else "a"
        row["persona_en"] = f"A {row['age']}-year-old {sex} living in Jinju, South Gyeongsang, working as {article} {job}." if row["occupation"] != "무직" else f"A {row['age']}-year-old {sex} living in Jinju, South Gyeongsang, and currently a university student."
        row["source"] = f"NVIDIA; {SOURCE}/tree/{REVISION}; CC BY 4.0; English summary added locally"
    directory = ROOT / "data"
    directory.mkdir(exist_ok=True)
    destination = directory / "personas.csv"
    with destination.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[*FIELDS, "persona_en", "source"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(sample)
    report = {"revision": REVISION, "seed": SEED, "city_age_candidates": len(candidates),
              "eligible": len(pool), "selected": len(sample),
              "selected_students": sum(row["occupation"] == "무직" for row in sample),
              "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()}
    (directory / "persona_selection.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    save_sample(fetch_candidates())
