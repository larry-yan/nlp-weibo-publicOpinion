"""
    https://weibo.com/ajax/feed/allGroups
    微博类别信息爬取 存csv文件
"""
import csv
import os.path

import numpy as np
import requests


def init_csv():
    """
    初始化操作，判断csv文件是否存在，不存在就创建一个
    :return:
    """
    if not os.path.exists('arcType_data.csv'):  # 存在则创建一个
        with open('arcType_data.csv', 'w', encoding='utf8',
                  newline='') as file:  # newline=''参数，参数用于控制换行符的行为 这表示禁用自动换行符转换，即写入文件时使用原始的换行符（例如\r\n或\n）。这对于处理CSV文件时避免不必要的空行特别有用。
            writer = csv.writer(file)
            writer.writerow([
                '类别标题(title)',
                '分组id(gid)',
                '分类id(containerid)'
            ])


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
    写入csv操作 a 追加 写入
    :param arcType:
    :return:
    """
    with open('arcType_data.csv', 'a', encoding='utf8',
              newline='') as file:
        writer = csv.writer(file)
        writer.writerow(row)


def parseJson(json):
    """
    解析Json数据
    :param json:
    :return:
    """
    arcTypeList = np.append(json['groups'][3]['group'], json['groups'][4]['group'])
    print(arcTypeList)
    for arcType in arcTypeList:
        arcType_title = arcType['title']
        gid = arcType['gid']
        containerid = arcType['containerid']
        writeToCsv([arcType_title, gid, containerid])


def start():
    init_csv()
    url = "https://weibo.com/ajax/feed/allGroups"
    jsonHtml = getJsonHtml(url, {})
    print(jsonHtml)
    parseJson(jsonHtml)


if __name__ == '__main__':
    start()
