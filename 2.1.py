import requests
import time
import json

class TiebaCommentCrawler:
    def __init__(self, tieba_name, tid, cookie, user_agent=None):
        """
        初始化贴吧评论爬虫
        :param tieba_name: 贴吧名称（如：python）
        :param tid: 帖子ID（从帖子链接中获取，如链接https://tieba.baidu.com/p/1234567890 中的1234567890）
        :param cookie: 登录百度贴吧后的Cookie字符串
        :param user_agent: 请求头的User-Agent，默认使用Chrome浏览器标识
        """
        self.tieba_name = tieba_name
        self.tid = tid
        self.cookie = cookie
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.session = requests.Session()  # 创建会话，复用连接
        # 设置请求头，模拟浏览器
        self.session.headers.update({
            "User-Agent": self.user_agent,
            "Cookie": self.cookie,
            "Referer": f"https://tieba.baidu.com/p/{tid}",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest"
        })

    def get_comments(self, page=1, page_size=50):
        """
        获取单页评论数据
        :param page: 页码（从1开始）
        :param page_size: 每页评论数量（最大50）
        :return: 评论列表（包含作者、内容、时间等信息），是否有下一页
        """
        # 贴吧评论API接口（移动端接口，稳定性较好）
        url = "https://tieba.baidu.com/p/comment"
        params = {
            "tid": self.tid,
            "pn": page,
            "rn": page_size,
            "t": int(time.time() * 1000),  # 时间戳，防止缓存
            "fid": "",  # 贴吧fid，留空会自动解析
            "un": self.tieba_name
        }

        try:
            # 发送GET请求，设置超时时间10秒
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()  # 抛出HTTP状态码异常（如403、500等）
            data = response.json()

            # 解析评论数据
            comment_list = []
            if data.get("errno") == 0 and "data" in data and "comment_list" in data["data"]:
                comments = data["data"]["comment_list"]
                for comment in comments:
                    comment_info = {
                        "author": comment.get("user_name", "未知用户"),
                        "content": comment.get("content", "").strip(),
                        "create_time": comment.get("create_time", ""),
                        "comment_id": comment.get("comment_id", ""),
                        "floor_num": comment.get("floor_num", "")
                    }
                    comment_list.append(comment_info)

                # 判断是否有下一页
                has_more = data["data"].get("has_more", 0) == 1
                return comment_list, has_more
            else:
                print(f"第{page}页数据解析失败，响应数据：{data}")
                return [], False

        except requests.exceptions.RequestException as e:
            print(f"获取第{page}页评论失败：{str(e)}")
            return [], False

    def crawl_all_comments(self, max_pages=None):
        """
        爬取所有评论（或指定最大页数）
        :param max_pages: 最大爬取页数，None表示爬取所有
        :return: 所有评论列表
        """
        all_comments = []
        page = 1
        has_more = True

        while has_more and (max_pages is None or page <= max_pages):
            print(f"正在爬取第{page}页评论...")
            comments, has_more = self.get_comments(page=page)
            if comments:
                all_comments.extend(comments)
                print(f"第{page}页爬取到{len(comments)}条评论")
            else:
                # 失败时重试一次
                print(f"第{page}页爬取失败，重试一次...")
                time.sleep(2)
                comments, has_more = self.get_comments(page=page)
                if comments:
                    all_comments.extend(comments)
                    print(f"第{page}页重试后爬取到{len(comments)}条评论")
                else:
                    print(f"第{page}页重试仍失败，跳过")

            page += 1
            # 设置请求间隔，避免高频请求被封
            time.sleep(1)

        print(f"爬取完成，共获取{len(all_comments)}条评论")
        return all_comments

if __name__ == "__main__":
    # -------------------------- 配置参数 --------------------------
    # 替换为你要爬取的贴吧名称
    TIEBA_NAME = "python"
    # 替换为你要爬取的帖子ID（从帖子链接中提取）
    TID = "10463121344"
    # 替换为你登录百度贴吧后的Cookie字符串（获取方式见下文）
    COOKIE = '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; H_PS_PSSID=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; BA_HECTOR=a0818k0g0k2ga00405812l2kalak241ko15u526; BDRCVFR[feWj1Vr5u3D]=I67x6TjHwwYf0; PSINO=3; delPer=0; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_WISE_SIDS=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA; USER_JUMP=-1; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; Hm_lpvt_292b2e1608b0823c1cb6beef7243ef34=1770035185; HMACCOUNT=959D0D57248E20FD; ab_sr=1.0.1_ZTdkNzExNGY4ZDBiNWRmYjNjYjNlMzEwZDZmYTRhNzhmZGI0ODcyOTVhZDA3ZGNhNjlkZTZjNzdhNTA1MGZiOWNhOWQ0MGZjYWQ4OTE3MWRjMTZmNzUyNmM4Zjk3NjcwMjgzZGRhNjNjMGJmZTkwZGJjNjJjZTIyMDc5YzdiMWUyMDA4NDZjMzVjOWNkNmYyYWFjNDYwMmUyNmI4YjJlZjA1MjczOTM0NTk4NjBiNzcwMDJhOWJmNjUyZDY4OTVh'''
    # 最大爬取页数（None表示爬取所有）
    MAX_PAGES = 5
    # -------------------------------------------------------------
    
    # 初始化爬虫
    crawler = TiebaCommentCrawler(
        tieba_name=TIEBA_NAME,
        tid=TID,
        cookie=COOKIE
    )

    # 爬取评论
    all_comments = crawler.crawl_all_comments(max_pages=MAX_PAGES)

    # 示例：打印前10条评论
    print("\n前10条评论示例：")
    for i, comment in enumerate(all_comments[:10], 1):
        print(f"\n{i}. 作者：{comment['author']}")
        print(f"   内容：{comment['content']}")
        print(f"   时间：{comment['create_time']}")
        print(f"   楼层：{comment['floor_num']}")

    # 示例：将评论保存到JSON文件
    with open("tieba_comments.json", "w", encoding="utf-8") as f:
        json.dump(all_comments, f, ensure_ascii=False, indent=4)
    print("\n评论已保存到 tieba_comments.json 文件")