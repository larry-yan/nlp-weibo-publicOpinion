"""
    微博评论内容 爬虫代码 把微博评论信息存到csv文件
    https://weibo.com/ajax/statuses/buildComments?is_reload=1&id=5251741869670966&is_show_bulletin=2&is_mix=0&count=20&type=feed&uid=2322312760&fetch_level=0&locale=zh-CN
"""
import csv
import os
import time
from datetime import datetime

import requests

from util.stringUtil import clean_string


def init_csv():
    """
    初始化操作，判断csv文件是否存在，不能存在就创建一个
    :return:
    """
    if not os.path.exists('comment_data.csv'):  # 不存在就创建一个
        with open('comment_data.csv', 'w', encoding='utf8',
                  newline='') as file:  # newline=''参数，参数用于控制换行符的行为 这表示禁用自动换行符转换，即写入文件时使用原始的换行符（例如\r\n或\n）。这对于处理CSV文件时避免不必要的空行特别有用。
            writer = csv.writer(file)
            writer.writerow([
                'id',  # 评论信息id
                'text_raw',  # 评论内容
                'created_at',  # 创建日期
                'source',  # 发布位置 少部分没有这个值
                'like_counts',  # 点赞数
                'articleId',  # 微博id
                'userId',  # 评论用户id
                'userName',  # 评论用户名称
                'gender',  # 性别
                'userHomeUrl'  # 评论用户主页地址
            ])


def getAllArticleList():
    """
    获取所有微博信息
    :return:
    """
    articleList = []
    with open('article_data.csv', 'r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        next(csv_reader)
        for article in csv_reader:
            articleList.append(article)
    return articleList


def getJsonHtml(url, params):
    """
    请求获取html内容，json数据格式
    :param url:
    :param params:
    :return:
    """
    headers = {
        'user-agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0",
        'cookie': "XSRF-TOKEN=yr3fVn7b6MhSsnWfNc5lES2f; SCF=Ah7ihew6cSYWfRzXuhHgRIHM_Ri1yIIVcl7ToJTE5hoWcSUelHoE98eBrQZl84UVIVn18XqsG9_yC1esxRNhGI8.; SUB=_2A25EWwisDeRhGe5O61sR8CbIyTiIHXVnGQRkrDV8PUNbmtAYLXXlkW9NdYiH5Rh7nCk-BFXqhwLEUd7_s3wFd3XY; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WWJXuOr_SWhnKkDXunA.vQf5JpX5KzhUgL.Fon7eh.7ehnXeoB2dJLoIpjLxK.L1-qLBK.LxKBLB.qLBK2LxK-L1K5L1KMt; ALF=02_1770456573; WBPSESS=LbthmA0v5QKQdbCwUm2Urcnrq7RYLkMxeY_AG5a7xnYIOURZeQOEQU2oiMdgev6-L6ADRs1H6-SYac4qlK7ZPobx9pXTPouQno1Yc-hb8tcwTNqg_QU4et_mFYf3rCQkFW5_O35gb4hVPG1NkLP5fg=="
    }
    response = requests.get(url, headers=headers, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        return None


def writeToCsv(row):
    """
    写入csv操作 a操作 尾部追加 写入操作
    :param row:
    :return:
    """
    with open('comment_data.csv', 'a', encoding='utf8',
              newline='') as file:
        writer = csv.writer(file)
        writer.writerow(row)


def parseJson(json, articleId):
    """
    解析json数据
    :param json:
    :param articleId:
    :return:
    """
    commentList = json['data']
    for comment in commentList:
        id = comment['id']
        text_raw = clean_string(comment['text_raw'])
        created_at = datetime.strptime(comment['created_at'], "%a %b %d %H:%M:%S %z %Y").strftime("%Y-%m-%d %H:%M:%S")
        source = comment.get('source', '来自').replace('来自', '').strip()
        like_counts = comment['like_counts']
        userId = comment['user']['id']
        userName = comment['user']['screen_name']
        gender = '男'
        g = comment['user']['gender']
        if g == 'f':
            gender = '女'
        userHomeUrl = 'https://weibo.com/u/%s' % comment['user']['id']

        writeToCsv([
            id,  # 评论信息id
            text_raw,
            created_at,
            source,
            like_counts,
            articleId,
            userId,
            userName,
            gender,
            userHomeUrl
        ])


def start():
    url = 'https://weibo.com/ajax/statuses/buildComments'
    init_csv()
    articleList = getAllArticleList()
    print("微博内容评论信息爬取开始")
    for article in articleList:
        print('正在爬取标题为：【%s】的微博评论数据' % article[1])
        time.sleep(1)
        params = {
            'id': article[0],
            'is_show_bulletin': 2
        }
        jsonHtml = getJsonHtml(url, params)
        if jsonHtml:
            parseJson(jsonHtml, article[0])
    print("微博内容评论信息爬取结束")


if __name__ == '__main__':
    start()
