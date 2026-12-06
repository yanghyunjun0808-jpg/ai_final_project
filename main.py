# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", "").strip())
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림

def 묶기(남김):    
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""    
    결과 = {}    
    for 날짜, 분류, 값 in 남김:        
        if 분류 not in 결과:            
            결과[분류] = [0, 0, 값]        # [합계, 건수, 최댓값]        
        결과[분류][0] = 결과[분류][0] + 값        
        결과[분류][1] = 결과[분류][1] + 1        
        if 값 > 결과[분류][2]:            
            결과[분류][2] = 값    
    return 결과

def 표_찍기(제목, 표, 단위):    
    """분류별 숫자 하나를 큰 값부터 찍는다."""    
    print()   
    print("[%s]" % 제목)    
    for 분류 in sorted(표, key=lambda k: -표[k]):        
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))
        
def 창(합계, 단위='원'):
    # 작은 창에 분류별 합계를 띄운다. 창을 닫아야 프로그램이 끝난다.
    try:
        import tkinter as tk
    except ImportError:
        print('(tkinter 가 없어 창은 건너뜁니다)')
        return
    try:
        루트 = tk.Tk()
    except tk.TclError:
        print('(화면이 없어 창은 건너뜁니다)')
        return
    루트.title('분류별 합계')
    for 분류, 값 in sorted(합계.items(), key=lambda x: -x[1]):
        tk.Label(루트, text=f'{분류}   {값:,} {단위}',
                 font=('맑은 고딕', 14)).pack(anchor='w', padx=20, pady=4)
    tk.Label(루트, text=f'전체 합계   {sum(합계.values()):,} {단위}',
             font=('맑은 고딕', 14, 'bold')).pack(anchor='w', padx=20, pady=8)
    루트.mainloop()                  # 창을 닫을 때까지 여기서 멈춤


def 분석하고_출력하기(남김, 설정):
    단위 = 설정['단위']
    묶음 = 묶기(남김)
    합계 = {k: v[0] for k, v in 묶음.items()}          # 새 줄
    표_찍기('분류별 합계', 합계, 단위)
    표_찍기('분류별 건수', {k: v[1] for k, v in 묶음.items()}, '건')
    표_찍기('분류별 최댓값', {k: v[2] for k, v in 묶음.items()}, 단위)
    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print('전체 평균: %.1f %s' % (전체합 / len(남김), 단위))
    else:
        print('전체 평균: 분석할 행이 없습니다')
    창(합계, 단위)                                      # 맨 마지막 줄


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
