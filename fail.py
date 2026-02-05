import requests
import time
import json
from bs4 import BeautifulSoup
import re

class TiebaCrawler:
    def __init__(self, tieba_name, tid=None, cookie=None, user_agent=None):
        """
        初始化贴吧爬虫
        :param tieba_name: 贴吧名称（如：asoul）
        :param tid: 帖子ID（可选，用于获取特定帖子评论）
        :param cookie: 登录百度贴吧后的Cookie字符串（可选）
        :param user_agent: 请求头的User-Agent，默认使用Chrome浏览器标识
        """
        self.tieba_name = tieba_name
        self.tid = tid
        self.cookie = self._clean_cookie(cookie) if cookie else None
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        self.session = requests.Session()
        
        # 更完整的请求头，模拟真实浏览器
        headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Cache-Control": "max-age=0",
        }
        
        if self.cookie:
            headers["Cookie"] = self.cookie
            
        self.session.headers.update(headers)

    def _clean_cookie(self, cookie_str):
        """清理cookie字符串，移除多余的换行符和空白字符"""
        if not cookie_str:
            return cookie_str
        # 移除开头和结尾的空白字符，并将多行合并为一行
        cleaned = ' '.join(cookie_str.split())
        return cleaned.strip()

    def _check_verification_page(self, response_text):
        """检查是否返回了验证页面"""
        verification_indicators = [
            '安全验证',
            '请完成以下验证码',
            '人机验证',
            'verify',
            'verification',
            'validate',
            'anti-spider'
        ]
        
        lower_text = response_text.lower()
        for indicator in verification_indicators:
            if indicator in lower_text:
                return True
        return False

    def get_posts_list(self, page=1):
        """
        获取贴吧内的帖子列表
        :param page: 页码（从1开始）
        :return: 帖子列表信息
        """
        url = "https://tieba.baidu.com/f"
        params = {
            "kw": self.tieba_name,
            "pn": (page - 1) * 50,  # 每页50个帖子
            "fr": "frs"
        }

        try:
            # 首先访问主页获取必要的token等信息
            if page == 1:
                home_url = f"https://tieba.baidu.com/f?kw={self.tieba_name}"
                print(f"访问贴吧主页以获取初始Cookie和页面信息: {home_url}")
                home_response = self.session.get(home_url, timeout=10)
                time.sleep(2)  # 给一些时间让页面加载
            
            # 然后再请求具体页面
            response = self.session.get(url, params=params, timeout=10)
            print(f"请求URL: {response.url}，{response}")
            response.raise_for_status()
            
            # 检查是否返回了验证页面
            if self._check_verification_page(response.text):
                print(f"第{page}页返回验证页面，可能需要更新Cookie或降低请求频率")
                return []
            
            soup = BeautifulSoup(response.text, 'html.parser')
            posts = []
            
            # 查找帖子列表元素 - 尝试多种可能的选择器
            thread_list_items = soup.find_all(['li'], class_=re.compile(r'j_thread_list|thread_list_item'))
            
            if not thread_list_items:
                # 如果上面的选择器没找到，尝试更通用的选择器
                thread_list_items = soup.find_all(['li', 'div'], class_=re.compile(r'thread'))
            
            for item in thread_list_items:
                # 尝试不同的标题选择器
                title_element = (item.find('a', class_='j_th_tit') or 
                               item.find('a', class_=re.compile(r'title')) or
                               item.find('div', class_=re.compile(r'title')))
                
                if title_element:
                    title = title_element.text.strip()
                    
                    # 提取帖子ID - 尝试多种方式
                    href = title_element.get('href', '') or title_element.get('data-href', '')
                    tid_match = re.search(r'/p/(\d+)', href)
                    tid = tid_match.group(1) if tid_match else ''
                    
                    # 提取作者 - 尝试多种选择器
                    author_element = (item.find('span', class_='frs-author-name') or
                                    item.find('a', class_='frs-author-name') or
                                    item.find(class_=re.compile(r'author')))
                    author = author_element.text.strip() if author_element else "未知作者"
                    
                    # 提取回复数
                    reply_num_element = (item.find('span', class_='threadlist_rep_num') or
                                       item.find(class_=re.compile(r'reply_num|rep_num')))
                    reply_num = reply_num_element.text.strip() if reply_num_element else "0"
                    
                    # 提取时间
                    time_element = (item.find('span', class_='threadlist_reply_date') or
                                  item.find(class_=re.compile(r'time|date')))
                    create_time = time_element.text.strip() if time_element else ""
                    
                    # 提取点击数
                    click_element = (item.find('span', class_='threadlist_click') or
                                   item.find(class_=re.compile(r'click')))
                    click_num = click_element.text.strip() if click_element else "0"
                    
                    post_info = {
                        "title": title,
                        "tid": tid,
                        "author": author,
                        "reply_num": reply_num,
                        "click_num": click_num,
                        "create_time": create_time
                    }
                    posts.append(post_info)
            
            return posts
        
        except Exception as e:
            print(f"获取第{page}页帖子列表失败：{str(e)}")
            return []

    def get_comments(self, tid, page=1, page_size=50):
        """
        获取单页评论数据
        :param tid: 帖子ID
        :param page: 页码（从1开始）
        :param page_size: 每页评论数量（最大50）
        :return: 评论列表（包含作者、内容、时间等信息），是否有下一页
        """
        # 贴吧评论API接口（移动端接口，稳定性较好）
        url = "https://tieba.baidu.com/p/comment"
        params = {
            "tid": tid,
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
            
            # 检查是否返回了验证页面
            if self._check_verification_page(response.text):
                print(f"获取帖子{tid}评论时返回验证页面")
                return [], False
                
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

    def crawl_all_comments(self, tid, max_pages=None):
        """
        爬取所有评论（或指定最大页数）
        :param tid: 帖子ID
        :param max_pages: 最大爬取页数，None表示爬取所有
        :return: 所有评论列表
        """
        all_comments = []
        page = 1
        has_more = True

        while has_more and (max_pages is None or page <= max_pages):
            print(f"正在爬取第{page}页评论...")
            comments, has_more = self.get_comments(tid=tid, page=page)
            if comments:
                all_comments.extend(comments)
                print(f"第{page}页爬取到{len(comments)}条评论")
            else:
                # 失败时重试一次
                print(f"第{page}页爬取失败，重试一次...")
                time.sleep(3)  # 增加重试前的延迟
                comments, has_more = self.get_comments(tid=tid, page=page)
                if comments:
                    all_comments.extend(comments)
                    print(f"第{page}页重试后爬取到{len(comments)}条评论")
                else:
                    print(f"第{page}页重试仍失败，跳过")

            page += 1
            # 设置请求间隔，避免高频请求被封
            time.sleep(2)  # 增加延迟

        print(f"爬取完成，共获取{len(all_comments)}条评论")
        return all_comments

    def crawl_all_posts(self, max_pages=10):
        """
        爬取所有帖子列表
        :param max_pages: 最大爬取页数
        :return: 所有帖子列表
        """
        all_posts = []
        
        for page in range(1, max_pages + 1):
            print(f"正在获取第{page}页帖子...")
            posts = self.get_posts_list(page=page)
            if posts:
                all_posts.extend(posts)
                print(f"第{page}页获取到{len(posts)}个帖子")
            else:
                print(f"第{page}页获取失败")
                
            # 添加延迟以避免请求过于频繁
            time.sleep(3)  # 增加延迟
        
        print(f"帖子列表爬取完成，共获取{len(all_posts)}个帖子")
        return all_posts


if __name__ == "__main__":
    # -------------------------- 配置参数 --------------------------
    # 替换为你要爬取的贴吧名称
    TIEBA_NAME = "asoul"  # 改为asoul贴吧
    # Cookie（可选）- 清理后的格式
    COOKIE = '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; H_WISE_SIDS=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; H_PS_PSSID=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BA_HECTOR=85ak0lag04a005ak2h8h8l2g802ha71ko8lj926; USER_JUMP=-1; ab_sr=1.0.1_ZjJjMWVmODM3MjIzZjY1ZTY0Nzg3ODU3MTczNzNkZTM3NTg2MTc1Mjc5MTRkZGZjODI0OGNjNzFjYzNkNzBmYTAxMGJiYmRjZGRiNmU5OTkwM2Y2YzM3NmYzOGM5NjY2MTU5ZDQ2MDlmMzc1ZGFmYzFlY2IwMGI1N2I4NTk5MTAzODgzZjAzMmM5NDE2ZDc5M2NlMTc2ZTkzNmZmZDczMmUwNjMwZGVjZTZkOGY0NTZlMjM2YTY3NzFjMjk1OWY2; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA'''   # -------------------------------------------------------------
    
    # 初始化爬虫
    crawler = TiebaCrawler(
        tieba_name=TIEBA_NAME,
        cookie=COOKIE
    )
    
    # 获取帖子列表
    print("开始获取帖子列表...")
    posts = crawler.crawl_all_posts(max_pages=1)  # 先只获取1页测试
    
    if posts:
        # 打印部分帖子信息作为示例
        print(f"\n获取到{len(posts)}个帖子，前10个帖子信息如下：")
        for i, post in enumerate(posts[:10]):
            print(f"{i+1}. 标题: {post['title']}")
            print(f"   作者: {post['author']}")
            print(f"   回复数: {post['reply_num']}")
            print(f"   点击数: {post['click_num']}")
            print(f"   时间: {post['create_time']}")
            print(f"   帖子ID: {post['tid']}")
            print("-" * 50)
    else:
        print("未能获取到帖子列表，可能是Cookie过期或被反爬虫机制阻止")
    
    # 如果你想爬取某个特定帖子的评论，可以这样做：
    if posts:
        # 获取第一个帖子的评论
        first_post_tid = posts[0]['tid']
        if first_post_tid:
            print(f"\n开始爬取帖子 {first_post_tid} 的评论...")
            comments = crawler.crawl_all_comments(tid=first_post_tid, max_pages=3)
            
            # 打印部分评论作为示例
            print(f"\n获取到{len(comments)}条评论，前5条评论如下：")
            for i, comment in enumerate(comments[:5]):
                print(f"{i+1}. 作者: {comment['author']}")
                print(f"   内容: {comment['content']}")
                print(f"   时间: {comment['create_time']}")
                print(f"   楼层: {comment['floor_num']}")
                print("-" * 50)
    
    # 将帖子列表保存到JSON文件
    with open("tieba_posts.json", "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=4)
    print("\n帖子列表已保存到 tieba_posts.json 文件")
    
    # 如果有评论数据，也保存到JSON文件
    if 'comments' in locals():
        with open("tieba_comments.json", "w", encoding="utf-8") as f:
            json.dump(comments, f, ensure_ascii=False, indent=4)
        print("评论已保存到 tieba_comments.json 文件")