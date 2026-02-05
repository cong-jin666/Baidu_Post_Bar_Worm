import requests
import json
import time
import random
from bs4 import BeautifulSoup
import re

class TiebaSpider:
    def __init__(self):
        # 使用你之前获取的Cookie
        self.cookie = '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; H_WISE_SIDS=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; H_PS_PSSID=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BA_HECTOR=85ak0lag04a005ak2h8h8l2g802ha71ko8lj926; USER_JUMP=-1; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA; ab_sr=1.0.1_YzBmNzI0OTQ2YTNjOTNjZDJkZTMzYzc4ZmEwZmI3NzI0OGNmYzI4NjNhNDNmNmUzY2U1NmI2NzQ2NjAxMDUwNzRlZWM4YjVlZmEwNjUzMGM0MmIxMmYxNzZiMmU5MmJiMjI1M2EyNWQxM2EwY2EyZWY3OGFhNTkxM2QwMmI1YzljOTk2ZTAxYmI4MTVmNjAxMDc3OTk3YzMxNWRlZmE4NjIzYTI3N2E0MGQ5MTA4MjEwY2M5NDhhOTU5MDBiNzYz'''
        # 设置请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Cookie': self.cookie,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
        
        # 创建会话
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_tieba_info(self, tieba_name, page=1):
        """
        获取贴吧基本信息
        """
        url = f"https://tieba.baidu.com/f"
        params = {
            'kw': tieba_name,
            'pn': (page - 1) * 50  # 每页50个帖子
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 获取帖子列表
            thread_list = soup.find_all('div', class_='t_con')
            threads = []
            
            for thread in thread_list:
                title_elem = thread.find('a', class_='j_th_tit')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    href = title_elem.get('href', '')
                    tid = re.search(r'/p/(\d+)', href)
                    tid = tid.group(1) if tid else ''
                    
                    # 获取回复数
                    reply_num_elem = thread.find('span', class_='threadlist_rep_num center_text')
                    reply_num = reply_num_elem.get_text(strip=True) if reply_num_elem else '0'
                    
                    # 获取发帖人
                    author_elem = thread.find('span', class_='tb_icon_author')
                    author = author_elem.get('title', '').replace('楼主', '') if author_elem else '未知'
                    
                    thread_info = {
                        'title': title,
                        'tid': tid,
                        'reply_num': reply_num,
                        'author': author
                    }
                    threads.append(thread_info)
            
            return threads
            
        except Exception as e:
            print(f"获取贴吧信息失败: {str(e)}")
            return []

    def get_post_content(self, post_id, max_pages=None):
        """
        获取帖子内容
        """
        all_posts = []
        page = 1
        
        while True:
            if max_pages and page > max_pages:
                break
                
            url = f"https://tieba.baidu.com/p/{post_id}"
            params = {'pn': page}
            
            try:
                print(f"正在获取第{page}页...")
                print(url)
                response = self.session.get(url, params=params, timeout=15)
                print(response.text)
                # 检查状态码
                if response.status_code == 403:
                    print(f"访问被拒绝 (403)，可能需要更新Cookie或降低请求频率")
                    break
                elif response.status_code == 404:
                    print(f"页面不存在 (404)，帖子ID可能无效")
                    break
                elif response.status_code != 200:
                    print(f"HTTP错误: {response.status_code}")
                    break
                
                response.raise_for_status()
                response.encoding = 'utf-8'
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 检查是否需要登录
                if '请输入验证码' in response.text or '需要输入验证码' in response.text:
                    print("访问受限，需要输入验证码")
                    break
                
                # 查找所有帖子内容
                post_elements = soup.find_all('div', class_=re.compile(r'l_post.*|j_l_post.*'))
                print(post_elements)
                
                if not post_elements:
                    print(f"第{page}页没有找到帖子内容，可能已到达最后一页")
                    break
                
                for post_elem in post_elements:
                    # 获取用户信息
                    user_elem = post_elem.find('a', class_='p_author_name')
                    username = user_elem.get_text(strip=True) if user_elem else '匿名用户'
                    
                    # 获取内容
                    content_elem = post_elem.find('div', class_='d_post_content')
                    if content_elem:
                        # 移除表情图片标签，只保留文字
                        for img in content_elem.find_all('img'):
                            img.decompose()
                        content = content_elem.get_text(strip=True)
                    else:
                        content = '无法获取内容'
                    
                    # 获取楼层
                    floor_elem = post_elem.find('li', class_='l_pager')
                    if not floor_elem:
                        floor_elem = post_elem.find('a', class_='j_pNumber')
                    floor = floor_elem.get_text(strip=True) if floor_elem else f'第{page}页'
                    
                    # 获取时间
                    time_elem = post_elem.find('span', class_='tail-info')
                    post_time = ''
                    if time_elem:
                        time_text = time_elem.get_text(strip=True)
                        time_match = re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}|\d{2}-\d{2} \d{2}:\d{2}', time_text)
                        if time_match:
                            post_time = time_match.group()
                    
                    if content and len(content) > 1:  # 过滤空内容
                        post_info = {
                            'username': username,
                            'content': content,
                            'floor': floor,
                            'time': post_time,
                            'page': page
                        }
                        
                        # 避免重复
                        if post_info not in all_posts:
                            all_posts.append(post_info)
                
                print(f"成功获取第{page}页内容，当前共有{len(all_posts)}条评论")
                
                # 检查是否还有下一页
                next_page_elem = soup.find('a', string=re.compile(r'下一页|下一页>'))
                if not next_page_elem:
                    print("已到达最后一页")
                    break
                
                page += 1
                time.sleep(random.uniform(2, 5))  # 增加延迟
                
            except requests.exceptions.Timeout:
                print(f"第{page}页请求超时，正在重试...")
                time.sleep(5)
                continue
            except Exception as e:
                print(f"获取第{page}页内容失败: {str(e)}")
                break
        
        return all_posts

    def get_comment_by_api(self, post_id):
        """
        尝试使用API获取评论（如果可用）
        """
        # 尝试使用多个可能的API端点
        api_endpoints = [
            f"https://tieba.baidu.com/p/totalComment?tid={post_id}&fid=1&pn=1&_={int(time.time() * 1000)}",
            f"https://tieba.baidu.com/mbapi/pb/comments?tid={post_id}&pn=1&see_lz=0&fid=1&_={int(time.time() * 1000)}",
            f"https://tiebac.baidu.com/c/f/pb/floor?kz={post_id}&pn=1&fid=1&_={int(time.time() * 1000)}"
        ]
        
        for api_url in api_endpoints:
            try:
                # 创建临时headers副本，添加API特定的头部
                temp_headers = self.headers.copy()
                temp_headers['Referer'] = f'https://tieba.baidu.com/p/{post_id}'
                temp_headers['X-Requested-With'] = 'XMLHttpRequest'
                
                response = self.session.get(
                    api_url, 
                    headers=temp_headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        
                        # 检查是否有错误
                        if 'no' in data and data['no'] != 0:
                            error_msg = data.get('error', '未知错误')
                            continue  # 尝试下一个API端点
                        
                        # 尝试解析不同格式的API响应
                        comments = self._parse_api_response(data, post_id)
                        print(comments)
                        
                        if comments:
                            return comments
                        else:
                            continue
                            
                    except json.JSONDecodeError:
                        continue
                else:
                    continue
                    
            except Exception:
                continue
        
        return []

    def _parse_api_response(self, data, post_id):
        """
        解析API响应数据
        """
        comments = []
        
        # 尝试不同的API响应格式
        # 格式1: 包含comment_list的格式
        if 'data' in data and 'comment_list' in data['data']:
            for comment_data in data['data']['comment_list'].values():
                if 'comment_info' in comment_data:
                    for comment in comment_data['comment_info']:
                        comment_info = {
                            'username': comment.get('uname', '匿名用户'),
                            'content': comment.get('content', ''),
                            'time': comment.get('now_time', ''),
                            'floor': comment.get('floor', '未知楼层')
                        }
                        comments.append(comment_info)
        
        # 格式2: 直接包含评论列表的格式
        elif 'data' in data and 'comment_list' in data['data']:
            if isinstance(data['data']['comment_list'], list):
                for comment in data['data']['comment_list']:
                    comment_info = {
                        'username': comment.get('uname', '匿名用户'),
                        'content': comment.get('content', ''),
                        'time': comment.get('now_time', ''),
                        'floor': comment.get('floor', '未知楼层')
                    }
                    comments.append(comment_info)
        
        # 格式3: mobile API格式
        elif 'data' in data and 'post_list' in data['data']:
            for post in data['data']['post_list']:
                if 'content' in post:
                    comment_info = {
                        'username': post.get('author', {}).get('user_name', '匿名用户'),
                        'content': post.get('content', ''),
                        'time': post.get('time', ''),
                        'floor': post.get('floor', '未知楼层')
                    }
                    comments.append(comment_info)
        
        # 格式4: pb floor API格式
        elif 'data' in data and 'floor_list' in data['data']:
            for floor in data['data']['floor_list']:
                for sub_post in floor.get('sub_post_list', []):
                    comment_info = {
                        'username': sub_post.get('author', {}).get('name', '匿名用户'),
                        'content': sub_post.get('content', ''),
                        'time': sub_post.get('time', ''),
                        'floor': sub_post.get('floor', '未知楼层')
                    }
                    comments.append(comment_info)
        
        return comments

    def search_posts_by_topic(self, topic, page=1):
        """
        根据主题搜索相关帖子
        :param topic: 搜索关键词/主题
        :param page: 搜索页码
        :return: 帖子列表（含tid、标题、作者、所属贴吧、回复数）
        """
        url = "https://tieba.baidu.com/f/search/res"
        params = {
            'qw': topic,       # 搜索关键词
            'pn': (page - 1) * 50,  # 每页50条结果
            'rn': 50,          # 每页显示数量
            'ie': 'utf-8'      # 编码
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            thread_list = soup.find_all('div', class_='s_post')
            threads = []
            
            for thread in thread_list:
                # 解析帖子标题和链接
                title_elem = thread.find('a', class_='bluelink')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                href = title_elem.get('href', '')
                tid_match = re.search(r'/p/(\d+)', href)
                tid = tid_match.group(1) if tid_match else ''
                
                # 解析回复数
                reply_num_elem = thread.find('span', class_='p_num')
                reply_num = reply_num_elem.get_text(strip=True).replace('回复', '') if reply_num_elem else '0'
                
                # 解析作者
                author_elem = thread.find('a', class_='p_author')
                author = author_elem.get_text(strip=True) if author_elem else '未知'
                
                # 解析所属贴吧
                tieba_elem = thread.find('a', class_='p_tieba')
                tieba_name = tieba_elem.get_text(strip=True) if tieba_elem else '未知'
                
                threads.append({
                    'title': title,
                    'tid': tid,
                    'reply_num': reply_num,
                    'author': author,
                    'tieba_name': tieba_name
                })
            
            return threads
            
        except Exception as e:
            print(f"第{page}页搜索失败: {str(e)}")
            return []

    def save_to_file(self, data, filename):
        """
        保存数据到文件
        """
        try:
            # 替换文件名中的特殊字符
            filename = filename.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"数据已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {str(e)}")

def main():
    spider = TiebaSpider()
    
    print("=" * 50)
    print("百度贴吧爬虫 v2.0")
    print("1. 按帖子ID爬取评论")
    print("2. 按贴吧名称爬取帖子列表")
    print("3. 按主题搜索相关帖子并爬取评论")
    print("=" * 50)
    
    choice = input("请选择操作模式 (1/2/3): ").strip()
    
    # 模式1: 按帖子ID爬取
    if choice == '1':
        post_id = input("请输入帖子ID: ").strip()
        if not post_id:
            print("帖子ID不能为空！")
            return
            
        print(f"\n正在爬取帖子 {post_id} 的内容...")
        print("【第一步】尝试API接口获取评论...")
        comments = spider.get_comment_by_api(post_id)
        
        if comments:
            print(f"API接口成功获取 {len(comments)} 条评论")
            for i, comment in enumerate(comments[:5], 1):
                print(f"{i}. [{comment['username']}] {comment['content'][:50]}...")
            filename = f"帖子_{post_id}_评论_API.json"
            spider.save_to_file(comments, filename)
        else:
            print("API接口获取失败，【第二步】尝试网页解析...")
            posts = spider.get_post_content(post_id)
            if posts:
                print(f"网页解析成功获取 {len(posts)} 条评论")
                for i, post in enumerate(posts[:5], 1):
                    print(f"{i}. [{post['username']}] {post['content'][:50]}...")
                filename = f"帖子_{post_id}_评论_网页.json"
                spider.save_to_file(posts, filename)
            else:
                print("未能获取到任何评论内容！")
    
    # 模式2: 按贴吧名称爬取帖子列表
    elif choice == '2':
        tieba_name = input("请输入贴吧名称: ").strip()
        if not tieba_name:
            print("贴吧名称不能为空！")
            return
            
        print(f"\n正在获取「{tieba_name}」贴吧的帖子列表...")
        threads = spider.get_tieba_info(tieba_name)
        
        if threads:
            print(f"共获取到 {len(threads)} 个帖子:")
            for i, thread in enumerate(threads, 1):
                print(f"{i}. {thread['title']} (ID: {thread['tid']}, 回复: {thread['reply_num']})")
            
            # 选择爬取单个帖子
            sub_choice = input("\n是否爬取某个帖子的评论？输入序号（0退出）: ").strip()
            if sub_choice.isdigit() and 0 < int(sub_choice) <= len(threads):
                selected = threads[int(sub_choice) - 1]
                print(f"\n正在爬取帖子: {selected['title']} (ID: {selected['tid']})")
                posts = spider.get_post_content(selected['tid'])
                if posts:
                    print(f"成功获取 {len(posts)} 条评论")
                    filename = f"帖子_{selected['tid']}_评论.json"
                    spider.save_to_file(posts, filename)
                else:
                    print("未能获取到评论内容！")
        else:
            print("未能获取到任何帖子！")
    
    # 模式3: 按主题搜索并爬取评论
    elif choice == '3':
        topic = input("请输入要搜索的主题/关键词: ").strip()
        if not topic:
            print("搜索主题不能为空！")
            return
        
        # 设置搜索页数
        page_input = input("请输入搜索页数（默认1页）: ").strip()
        search_pages = int(page_input) if page_input.isdigit() and int(page_input) > 0 else 1
        
        print(f"\n正在搜索「{topic}」相关帖子，共搜索 {search_pages} 页...")
        all_threads = []
        
        # 多页搜索
        for page in range(1, search_pages + 1):
            threads = spider.search_posts_by_topic(topic, page)
            if threads:
                all_threads.extend(threads)
                print(f"第{page}页搜索到 {len(threads)} 个帖子")
                time.sleep(random.uniform(1, 3))  # 防反爬延迟
            else:
                print(f"第{page}页无结果，停止搜索")
                break
        
        # 去重（按tid）
        unique_threads = []
        seen_tids = set()
        for t in all_threads:
            if t['tid'] and t['tid'] not in seen_tids:
                seen_tids.add(t['tid'])
                unique_threads.append(t)
        
        if not unique_threads:
            print("未搜索到任何相关帖子！")
            return
        
        # 展示搜索结果
        print(f"\n共搜索到 {len(unique_threads)} 个不重复的相关帖子:")
        for i, t in enumerate(unique_threads, 1):
            print(f"{i}. [{t['tieba_name']}] {t['title'][:40]}... (ID: {t['tid']}, 回复: {t['reply_num']})")
        
        # 选择是否爬取评论
        crawl_choice = input("\n是否爬取这些帖子的评论？(y/n，默认n): ").strip().lower()
        if crawl_choice != 'y':
            # 仅保存搜索结果
            search_filename = f"主题_{topic}_搜索结果.json"
            spider.save_to_file(unique_threads, search_filename)
            return
        
        # 批量爬取评论
        all_comments = {}
        print("\n开始批量爬取评论（API优先，失败则网页解析）...")
        for i, t in enumerate(unique_threads, 1):
            tid = t['tid']
            title = t['title']
            print(f"\n[{i}/{len(unique_threads)}] 处理帖子 {tid} 《{title[:30]}...》")
            
            # 先试API，再试网页
            comments = spider.get_comment_by_api(tid)
            if not comments:
                print("API失败，尝试网页解析...")
                comments = spider.get_post_content(tid)
            
            all_comments[tid] = {
                'post_info': t,
                'comments': comments
            }
            print(f"获取到 {len(comments)} 条评论")
            time.sleep(random.uniform(2, 5))  # 防反爬延迟
        
        # 保存结果
        comment_filename = f"主题_{topic}_帖子评论合集.json"
        spider.save_to_file(all_comments, comment_filename)
        total_comments = sum(len(v['comments']) for v in all_comments.values())
        print(f"\n爬取完成！总计处理 {len(all_comments)} 个帖子，获取 {total_comments} 条有效评论")
        print(f"结果已保存到: {comment_filename}")
    
    # 无效选择
    else:
        print("无效的选择！请输入 1/2/3")

if __name__ == '__main__':
    main()