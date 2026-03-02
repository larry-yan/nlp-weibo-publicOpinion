"""
    微博内容爬取，以及存csv文件
    请求 URL
https://weibo.com/ajax/feed/hottimeline?since_id=0&refresh=0&group_id=102803&containerid=102803&extparam=discover%7Cnew_feed&max_id=0&count=10
"""
import csv
import os
import time
from datetime import datetime
import requests
from util.stringUtil import clean_string


def init_csv():
    """
    初始化操作，判断csv文件是否存在，不存在就创建一个
    :return:
    """
    if not os.path.exists('article_data.csv'):  # 存在则创建一个
        with open('article_data.csv', 'w', encoding='utf8',
                  newline='') as file:  # newline=''参数，参数用于控制换行符的行为 这表示禁用自动换行符转换，即写入文件时使用原始的换行符（例如\r\n或\n）。这对于处理CSV文件时避免不必要的空行特别有用。
            writer = csv.writer(file)
            writer.writerow([
                'id',  # 帖子id
                'text_raw',  # 内容
                'reposts_count',  # 转发总数
                'comments_count',  # 评论总数
                'attitudes_count',  # 点赞总数
                'region_name',  # 发布位置 少部分没有这个值
                'created_at',  # 创建日期
                'articleType',  # 帖子类型
                'articleUrl',  # 帖子地址   https://weibo.com/userid/mblogid
                'authorId',  # 用户id
                'authorName',  # 用户名称
                'authorHomeUrl'  # 用户主页地址
            ])


def getJsonHtml(url, params):
    """
    请求获取html内容，json数据格式
    :param url:
    :param params:
    :return:
    """
    # Cookie中的XSRF-TOKEN值
    xsrf_token = "yr3fVn7b6MhSsnWfNc5lES2f"

    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-encoding': 'gzip, deflate, br, zstd',
        'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'client-version': '3.0.0',
        'cookie': "XSRF-TOKEN=yr3fVn7b6MhSsnWfNc5lES2f; SCF=Ah7ihew6cSYWfRzXuhHgRIHM_Ri1yIIVcl7ToJTE5hoWcSUelHoE98eBrQZl84UVIVn18XqsG9_yC1esxRNhGI8.; SUB=_2A25EWwisDeRhGe5O61sR8CbIyTiIHXVnGQRkrDV8PUNbmtAYLXXlkW9NdYiH5Rh7nCk-BFXqhwLEUd7_s3wFd3XY; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WWJXuOr_SWhnKkDXunA.vQf5JpX5KzhUgL.Fon7eh.7ehnXeoB2dJLoIpjLxK.L1-qLBK.LxKBLB.qLBK2LxK-L1K5L1KMt; ALF=02_1770456573; WBPSESS=LbthmA0v5QKQdbCwUm2Urcnrq7RYLkMxeY_AG5a7xnbf8_YnZK2ruDBVoBbWJkO9RBt6zZuMevtPXcXdMQhKx4NgEN4TbTYGUCJs9CoVgPUXra-Swj465PAcTqAYlC6VevRLf-LdQZwSf1uA1UItdA==",
        'referer': 'https://weibo.com/hot',
        'sec-ch-ua': '"Microsoft Edge";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0',
        'x-requested-with': 'XMLHttpRequest',
        'x-xsrf-token': xsrf_token
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        print(f'请求URL: {response.url}')
        print(f'请求参数: {params}')
        print(f'响应状态码: {response.status_code}')

        if response.status_code == 200:
            print(f'响应内容前100字符: {response.text[:100]}')
            return response.json()
        else:
            print(f'请求失败，状态码: {response.status_code}')
            return None
    except requests.exceptions.RequestException as e:
        print(f'请求异常: {e}')
        return None


def getAllTypeList():
    """
    获取所有微博类别信息
    :return:
    """
    allTypeList = []
    with open('arcType_data.csv', 'r', encoding='utf8',
              newline='') as file:  # newline=''参数，参数用于控制换行符的行为 这表示禁用自动换行符转换，即写入文件时使用原始的换行符（例如\r\n或\n）。这对于处理CSV文件时避免不必要的空行特别有用。
        reader = csv.reader(file)
        next(reader)
        for articleType in reader:
            allTypeList.append(articleType)
    return allTypeList


def writeToCsv(row):
    """
    写入csv操作 a 追加 写入
    :param arcType:
    :return:
    """
    with open('article_data.csv', 'a', encoding='utf8',
              newline='') as file:
        writer = csv.writer(file)
        writer.writerow(row)


def parseJson(json, articleType):
    """
    解析Json数据
    :param json:
    :param json:
    :return:
    """
    articleList = json['statuses']
    for article in articleList:
        id = article['id']
        text_raw = clean_string(article['text_raw'])
        reposts_count = article['reposts_count']
        comments_count = article['comments_count']
        attitudes_count = article['reposts_count']
        region_name = article.get('region_name', '发布于').replace('发布于', '').strip()
        created_at = datetime.strptime(article['created_at'], "%a %b %d %H:%M:%S %z %Y").strftime("%Y-%m-%d %H:%M:%S")
        articleUrl = 'https://weibo.com/%s/%s' % (article['user']['id'], article['mblogid'])
        authorId = article['user']['id']
        authorName = article['user']['screen_name']
        authorHomeUrl = 'https://weibo.com/u/%s' % article['user']['id']
        writeToCsv([
            id,
            text_raw,
            reposts_count,
            comments_count,
            attitudes_count,
            region_name,
            created_at,
            articleType,
            articleUrl,
            authorId,
            authorName,
            authorHomeUrl
        ])


def start():
    # 使用基础URL，参数通过params传递
    url = 'https://weibo.com/ajax/feed/hottimeline'
    init_csv()
    allTypeList = getAllTypeList()
    print(allTypeList)
    print("微博内容爬取开始")

    for articleType in allTypeList:
        print('正在爬取类型为：【%s】的微博数据' % articleType[0])
        time.sleep(2)  # 增加延迟，避免请求过快

        # 构建完整的请求参数
        params = {
            'since_id': '0',
            'refresh': '0',
            'group_id': articleType[1],
            'containerid': articleType[2],
            'extparam': 'discover|new_feed',
            'max_id': '0',
            'count': '10'
        }

        jsonHtml = getJsonHtml(url, params)
        if jsonHtml is None:
            print(f'错误：爬取【{articleType[0]}】失败，响应为空，跳过该类型')
            continue

        # 检查返回的数据结构
        if 'statuses' not in jsonHtml:
            print(f'警告：【{articleType[0]}】返回数据中没有statuses字段，跳过该类型')
            print(f'返回数据: {jsonHtml}')
            continue

        parseJson(jsonHtml, articleType[0])
        print(f'成功爬取【{articleType[0]}】类型的微博数据')
    print("微博内容爬取结束")


if __name__ == '__main__':
    """
    https://weibo.com/ajax/feed/hottimeline
    """
    start()
