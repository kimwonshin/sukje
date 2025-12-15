from fastapi import FastAPI, Query
from bs4 import BeautifulSoup
from requests import get
from pydantic import BaseModel, Field
from typing import Annotated, Literal, Optional

app = FastAPI()

class CRange(BaseModel):
    start:int=1
    stop:int=45
    step:int=1

class Ccond(BaseModel):
    num:int=0
    cond:str="MORE"
    cnt:int=45
#문자열 제한, 숫자 제한
@app.post('/')
#번호 순, 횟수 순, #숫자 범위 선택 range or list, #reverse 여부, #(횟수 이상/이하, 뽑을 개수) 만 뽑기
def number(orderby:Annotated[str,Query()]="CNT", Range:Annotated[tuple[int,int,int],Query()]=[1,45,1], reverse:Annotated[str,Query()]="T", cond:Annotated[tuple[Optional[int], str, int],Query()]=(0, "MORE", 45)):
    
    #html 크롤링
    url=('https://www.dhlottery.co.kr/gameResult.do?method=statByNumber')
    response=get(url)
    soup = BeautifulSoup(response.content, "html.parser")

    #데이터 추출
    tr = soup.select('tbody')[1].select('tr')
    balls = []
    for i in tr:
        balls.append([int(i.select('td')[0].text),int(i.select('td')[2].text)])
    
    cret=[]

    #orderby
    if orderby=='NUM':
        key=lambda i:i[0]
    elif orderby=='CNT':
        key=lambda i:i[1]
    else:
        key=lambda i:i[0]

    #Range
    
    for i in range(Range[0]-1, Range[1], Range[2]):
        cret.append(balls[i])

    #reverse
    if reverse=="F":
        reverse=False
    elif reverse=="T":
        reverse=True
    else:
        reverse=True

    #cond
    if cond[1]=="MORE":
        creverse=True
        ccond=lambda x,y:x>=y
    elif cond[1]=="LESS":
        creverse=False
        ccond=lambda x,y:x<=y
    else:
        creverse=True
        ccond=lambda x,y:x>=y
    cnt=0
    ctmp=sorted(cret, key=lambda i:i[1], reverse=creverse)
    cret=[]
    for i in ctmp:
        if ccond(i[1],cond[0]) and cnt < cond[2] and cond[2] > 0:
            cnt+=1
            cret.append(i)
        else:
            break

    ret=sorted(cret,key=key, reverse=reverse)
    print(len(ret))
    print(ret)
    return ret


