import requests
import json
import time
import random
from bs4 import BeautifulSoup
import re

class TiebaSpider:
    def __init__(self):
        # 使用你之前获取的Cookie
        self.cookie = '''XFI=6d5781b0-fd14-11f0-b4d1-530b4b5e0282; XFCS=27F92DB1235621B6344281159D476775C009B3A6E4D313B8C5A2A1DCD254803F; XFT=l+X0I26Eu3xseU81k4rmoUtXdX/StXnAb5uji0BPANU=; MAWEBCUID=web_miUdLWKKAWxtyFuGGzabCaeeMYSsOwKXHXrotCXagFIsGVngRi; H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; ZFY=8hVUmvkBJXhIyLg6:Ag2nkoNwtBnQnKQ9jLPwboT4BY4:C; PSINO=3; delPer=0; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_PS_PSSID=63146_66991_67048_67112_67132_67152_67232_67294_67318_67316_67314_67321_67302_67412_67451_67460_67501_67486_67565_67569_67538_67551_67613_67602_67636; H_WISE_SIDS=63146_66991_67048_67112_67132_67152_67232_67294_67318_67316_67314_67321_67302_67412_67451_67460_67501_67486_67565_67569_67538_67551_67613_67602_67636; BAIDU_WISE_UID=wapp_1769690657474_762; BAIDU_SSP_lcr=https://www.google.com/; arialoadData=false; ppfuid=FOCoIC3q5fKa8fgJnwzbE67EJ49BGJeplOzf+4l4EOvDuu2RXBRv6R3A1AZMa49I27C0gDDLrJyxcIIeAeEhD8JYsoLTpBiaCXhLqvzbzmvy3SeAW17tKgNq/Xx+RgOdb8TWCFe62MVrDTY6lMf2GrfqL8c87KLF2qFER3obJGk7i4la4XQb80PwZafY+lW6GEimjy3MrXEpSuItnI4KD0sqHqc2me6KE1ZNSPW0M69A/7CGVmOwrkF5SOBpQRtdVcgE1G2oAmQmIVg82bQFMRJsVwXkGdF24AsEQ3K5XBbh9EHAWDOg2T1ejpq0s2eFy9ar/j566XqWDobGoNNfmfpaEhZpob9le2b5QIEdiQfw7g5LJeEc9GIXBemEfc1jFCMUN0p4SXVVUMsKNJv2Twf3kvwvNr6RI6q3unUwuiQt6cYpWyqHjM9ohi141qpDzkWOdjFiy1eD/0R8HcRWYlNwh+8Tcxj3F1xiQ6fFGkOp+HBavJhpxl858h16cMtKQmxzisHOxsE/KMoDNYYE7ucLE22Bi0Ojbor7y6SXfVj7+B4iuZO+f7FUDWABtt/WWQqHKVfXMaw5WUmKnfSR5wwQa+N01amx6X+p+x97kkGmoNOSwxWgGvuezNFuiJQdt51yrWaL9Re9fZveXFsIu/gzGjL50VLcWv2NICayyI8BE9m62pdBPySuv4pVqQ9Sl1uTC//wIcO7QL9nm+0N6JgtCkSAWOZCh7Lr0XP6QztjlyD3bkwYJ4FTiNanaDaDf9/EPXvfy15otXjVUAKCfjXhU3iNVMWdrTnJrflPV4mpxmYCJZNrnRUkSIDHL7jJSGk66HDxtjKMU4HPNa0dthF7UsHf7NW9eE+gwuTQSa7GLWfOy9+ap4iFBQsmjpefgOF89jAHLbnVUejtrqqvdVSQ/4gzJOb0DGzeEZ5GeyPwQqGjoJggZtQeSspE23aAXlV3f0HZXSpuSxTnDK9hXEGPxoGSsv4FoaYtA5HyIVXgBRkDPTwtXjYtgzmW74m0fDU2MZaxpBZZF8YurfocYcmDdcxFKeoIFQmVqAoAU+3YcXQt2xKThZZyV1v3sCvnzidUZtKM9cRRUfRWBtQSb50APM+gs/408xg7KHCB8AOKpZpfIpPhQ0RJhew8GR0aTqYsJo1IRCwM3UbbrvtJ7eqPMNzJcGcSYcQWm1FubInMonve94c+p8Vi2wc72MfReeFiTzMp1G6pDt2e40gPDGbdQI+jba4UjRlyA+9CbTXeo25gLlwEeBBlbK/gwjLfyky6FPenbJgt/vQK9TAiTA==; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676; HMACCOUNT=959D0D57248E20FD; USER_JUMP=-1; video_bubble0=1; st_key_id=17; wise_device=0; XFI=70bf6c30-fd11-11f0-bad6-e3586795e35a; XFCS=993409B229D641C446E9627382A93FD64DDEDF894310C120D0F9850356FE9029; XFT=nxb3i0OrKu+9l/D33Y1u5sQsCqcAZEZEHTbi/EumR24=; Hm_lpvt_292b2e1608b0823c1cb6beef7243ef34=1769691189; BA_HECTOR=aga12l050500040la50l0gal00a0ak1knmm1l27; ariaappid=c890648bf4dd00d05eb9751dd0548c30; ariauseGraymode=false; st_data=ca2b4b9651dcf0ce890a57e118df9a756f65ce63a94cafc721bd507b28e93c1282a4e9e9d557e3b277a1605bcfb9607ed44833097666db028d5b1f306f80240a129717a7de960e14600d2dc32cd1cccc54b8dab926acfd0d06bfcb3899a9c889952cd073972bd8dfc10be49e6c999dfdf18c50a0af215893ab2527e25e98ba6de191bb4f70e68774607844a4584e6297; st_sign=3c784b27; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkzghzuv&sl=1&tt=n5&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=1f3"; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA; STOKEN=8ddb753604a54c30fbe92a863f7eb4c56904c4a6c4825553241aafd0bfba7d39; __bid_n=19281afdb9785928106f72; TIEBAUID=010f689d0d92abad392d6997; ab_sr=1.0.1_NmM2MDA2YzdjZTM1NTIxNDE1NzljZjA2MGExMmYzODgzMmFhZWQ4OTE5MGI0YmY0ZTdlZWM3NjhlMzFkNDE1NzhkN2JjOTlhMjNjNjgwZjIxNjdhMTczODUyMWVkYTAxNWY5ZTdjNmE5MWY1NGYwYmI0YTA5OTQ1YWVjZjNkMzk4ODExMDNkMjM5YmVjOGMyYTk0ZjgzOGVjZWVmYjc4NzQ5YjFhNTI4Y2EzYjg0N2Y3MjI1NDU1N2E4NTRkNDQ0'''

        # 设置请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Cookie': self.cookie,
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'X-Requested-With': 'XMLHttpRequest',
            'Referer': 'https://tieba.baidu.com/',
            'Origin': 'https://tieba.baidu.com',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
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
                response = self.session.get(url, params=params, timeout=15)
                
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
        修复版：使用正确的API端点和参数
        """
        # 尝试使用多个可能的API端点
        api_endpoints = [
            f"https://tieba.baidu.com/p/totalComment?tid={post_id}&fid=1&pn=1&_={int(time.time() * 1000)}",
            f"https://tieba.baidu.com/mbapi/pb/comments?tid={post_id}&pn=1&see_lz=0&fid=1&_={int(time.time() * 1000)}",
            f"https://tiebac.baidu.com/c/f/pb/floor?kz={post_id}&pn=1&fid=1&_={int(time.time() * 1000)}"
        ]
        
        for api_url in api_endpoints:
            try:
                print(f"尝试API端点: {api_url}")
                
                # 创建临时headers副本，添加API特定的头部
                temp_headers = self.headers.copy()
                temp_headers['Referer'] = f'https://tieba.baidu.com/p/{post_id}'
                temp_headers['X-Requested-With'] = 'XMLHttpRequest'
                
                response = self.session.get(
                    api_url, 
                    headers=temp_headers,
                    timeout=10
                )
                
                print(f"API响应状态码: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        print(f"API响应数据结构: {list(data.keys()) if isinstance(data, dict) else type(data)}")
                        
                        # 检查是否有错误
                        if 'no' in data and data['no'] != 0:
                            error_msg = data.get('error', '未知错误')
                            print(f"API返回错误: {error_msg}")
                            continue  # 尝试下一个API端点
                        
                        # 尝试解析不同格式的API响应
                        comments = self._parse_api_response(data, post_id)
                        
                        if comments:
                            print(f"成功解析到 {len(comments)} 条评论")
                            return comments
                        else:
                            print("API响应中未找到评论数据")
                            continue
                            
                    except json.JSONDecodeError as e:
                        print(f"API响应不是JSON格式: {str(e)}")
                        print(f"响应内容预览: {response.text[:200]}...")
                        continue
                else:
                    print(f"API请求失败，状态码: {response.status_code}")
                    continue
                    
            except Exception as e:
                print(f"API请求异常: {str(e)}")
                continue
        
        print("所有API端点都失败了")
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

    def save_to_file(self, data, filename):
        """
        保存数据到文件
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"数据已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {str(e)}")

def main():
    spider = TiebaSpider()
    
    print("百度贴吧爬虫")
    print("1. 按帖子ID爬取")
    print("2. 按贴吧名称爬取帖子列表")
    
    choice = input("请选择模式 (1 或 2): ").strip()
    
    if choice == '1':
        post_id = input("请输入帖子ID: ").strip()
        if not post_id:
            print("帖子ID不能为空")
            return
            
        print(f"正在爬取帖子 {post_id} 的内容...")
        print("首先尝试使用API获取评论...")
        comments = spider.get_comment_by_api(post_id)
        
        if comments:
            print(f"通过API成功获取 {len(comments)} 条评论")
            for i, comment in enumerate(comments[:5], 1):  # 显示前5条
                print(f"{i}. [{comment['username']}] {comment['content'][:50]}...")
            
            # 保存结果
            filename = f"帖子_{post_id}_评论_API.json"
            spider.save_to_file(comments, filename)
        else:
            print("API方式未获取到评论，尝试网页爬取...")
            posts = spider.get_post_content(post_id)
            
            if posts:
                print(f"成功获取 {len(posts)} 条评论")
                for i, post in enumerate(posts[:5], 1):  # 显示前5条
                    print(f"{i}. [{post['username']}] {post['content'][:50]}...")
                
                # 保存结果
                filename = f"帖子_{post_id}_评论_网页.json"
                spider.save_to_file(posts, filename)
            else:
                print("未能获取到任何内容")
    
    elif choice == '2':
        tieba_name = input("请输入贴吧名称: ").strip()
        if not tieba_name:
            print("贴吧名称不能为空")
            return
            
        print(f"正在获取贴吧 {tieba_name} 的帖子列表...")
        threads = spider.get_tieba_info(tieba_name)
        
        if threads:
            print(f"获取到 {len(threads)} 个帖子:")
            for i, thread in enumerate(threads, 1):
                print(f"{i}. {thread['title']} (ID: {thread['tid']}, 回复: {thread['reply_num']})")
            
            # 询问是否要爬取某个帖子
            choice = input("\n是否要爬取某个帖子的内容? 输入帖子序号 (或输入0退出): ").strip()
            if choice.isdigit() and int(choice) > 0 and int(choice) <= len(threads):
                selected_thread = threads[int(choice) - 1]
                print(f"正在爬取帖子: {selected_thread['title']}")
                
                posts = spider.get_post_content(selected_thread['tid'])
                
                if posts:
                    print(f"成功获取 {len(posts)} 条评论")
                    # 保存结果
                    filename = f"帖子_{selected_thread['tid']}_评论.json"
                    spider.save_to_file(posts, filename)
                else:
                    print("未能获取到任何内容")
        else:
            print("未能获取到帖子列表")
    
    else:
        print("无效选择")

if __name__ == '__main__':
    main()