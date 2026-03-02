"""
单独执行数据库导入操作
"""
import os
import traceback
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('mysql+pymysql://root:123456@localhost:3306/db_weibo?charset=utf8mb4')


def saveToDb():
    """
    持久化到数据库
    """
    try:
        print("正在读取数据库现有数据...")
        # 使用 read_sql_table 替代 read_sql（兼容性更好）
        oldArticleDb = pd.read_sql_table('t_article', engine)
        print(f"✅ 数据库现有微博数据：{len(oldArticleDb)} 条")

        newArticleCsv = pd.read_csv('article_data.csv')
        print(f"✅ CSV文件微博数据：{len(newArticleCsv)} 条")

        concatArticlePd = pd.concat([newArticleCsv, oldArticleDb])
        resultArticlePd = concatArticlePd.drop_duplicates(subset='id', keep='last')
        print(f"✅ 合并去重后：{len(resultArticlePd)} 条")

        resultArticlePd.to_sql('t_article', con=engine, if_exists='replace', index=False)
        print("✅ 微博数据导入成功！")

        oldCommentDb = pd.read_sql_table('t_comment', engine)
        print(f"✅ 数据库现有评论数据：{len(oldCommentDb)} 条")

        newCommentCsv = pd.read_csv('comment_data.csv')
        print(f"✅ CSV文件评论数据：{len(newCommentCsv)} 条")

        concatCommentPd = pd.concat([newCommentCsv, oldCommentDb])
        resultCommentPd = concatCommentPd.drop_duplicates(subset='id', keep='last')
        print(f"✅ 合并去重后：{len(resultCommentPd)} 条")

        resultCommentPd.to_sql('t_comment', con=engine, if_exists='replace', index=False)
        print("✅ 评论数据导入成功！")

    except Exception as e:
        print(f'异常：{e}')
        traceback.print_exc()
        print("\n尝试首次导入...")
        # 如果表不存在或为空，直接导入
        try:
            newArticleCsv = pd.read_csv('article_data.csv')
            newCommentCsv = pd.read_csv('comment_data.csv')

            print(f"正在导入 {len(newArticleCsv)} 条微博数据...")
            newArticleCsv.to_sql('t_article', con=engine, if_exists='replace', index=False)
            print("✅ 微博数据导入成功！")

            print(f"正在导入 {len(newCommentCsv)} 条评论数据...")
            newCommentCsv.to_sql('t_comment', con=engine, if_exists='replace', index=False)
            print("✅ 评论数据导入成功！")
        except Exception as e2:
            print(f"❌ 导入失败: {e2}")
            traceback.print_exc()
            return

    # 导入成功后删除CSV文件（可选）
    try:
        # 如果不想删除CSV文件，可以注释掉下面两行
        # os.remove('article_data.csv')
        # os.remove('comment_data.csv')
        # print("✅ 临时CSV文件已清理")
        print("✅ CSV文件保留，可手动删除")
    except Exception as e:
        print(f"⚠️ 清理CSV文件失败: {e}")


if __name__ == '__main__':
    print("=" * 50)
    print("开始执行数据库导入操作...")
    print("=" * 50)
    saveToDb()
    print("=" * 50)
    print("数据库导入操作完成！")
    print("=" * 50)
