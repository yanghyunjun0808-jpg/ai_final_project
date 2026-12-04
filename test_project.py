import pytest
import config
from main import 정제, 읽기

설정 = config.설정()
최댓값 = 설정["최댓값"]

def 행(분류, 값):
    """테스트용 행 하나 — 열 이름은 config.py 에서 가져온다."""    
    return {설정["날짜열"]: "2026-03-01", 설정["분류열"]: 분류, 설정["수치열"]: 값}

def test_정상_행은_남는다():
    남김, 버림 = 정제([행("식비", "12000")], 설정)
    assert 남김 == [("2026-03-01", "식비", 12000)]

def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("식비", "")], 설정)
    assert 남김 == []    
    assert 버림["수치가 비어 있음"] == 1

def test_최댓값_초과_행은_버린다():            #   Ų    
    with pytest.raises(FileNotFoundError):        
        읽기("data/최댓값초과.csv")
        
@pytest.mark.parametrize("값, 기대치", [    
    (최댓값 - 1, True), (최댓값, True), (최댓값 + 1, False),
])

def test_최댓값_범위_내_행은_남는다(값, 기대치):       #   Ų    
    남김, 버림 = 정제([행("식비", str(값))], 설정)    
    assert (len(남김) == 1) == 기대치

def test_쉼표_포함_수치는_정상적으로_처리된다():    
    남김, 버림 = 정제([행("식비", "35,366")], 설정)    
    assert 남김 == [("2026-03-01", "식비", 35366)]