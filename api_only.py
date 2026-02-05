import requests
import json
import time
import random
from bs4 import BeautifulSoup
import re

class TiebaSpider:
    def __init__(self):
        # 使用你之前获取的Cookie
        self.cookie = '''XFI=63251820-02a9-11f1-9bd7-d59c2580ad53; XFCS=B653072E23CB31C620D1C6F538335CD456A8CF707FFA55983BB8446C72A188F5; XFT=V+FXfViXZdYxWDz64g32/s9PETItmZtnVZAuOn1RNS4=; H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; H_PS_PSSID=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BA_HECTOR=85ak0lag04a005ak2h8h8l2g802ha71ko8lj926; USER_JUMP=-1; BDRCVFR[feWj1Vr5u3D]=I67x6TjHwwYf0; PSINO=3; delPer=0; H_WISE_SIDS=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=ml9h7wfh&sl=1&tt=m6&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=1e3&ul=1zk&hd=201"; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185,1770299032; HMACCOUNT=959D0D57248E20FD; Hm_lpvt_292b2e1608b0823c1cb6beef7243ef34=1770301341; XFI=0b79d830-02a5-11f1-82a1-8d302590e29b; XFCS=56E2DA95505369FFF728E2AF046D8674DBB609147A707819101135708FA6A102; XFT=NBlxrDJt0oIwNBNIKCK4gLLtZVedV4eQklSF5ug6zh4=; ab_sr=1.0.1_NDAzZThkZTkxYmZhNzVjZjMyMjJhZjRjMTYwOTBkM2E5M2I2OTM5ZTU3OTA5MmQwNWZkYjQ0MzdjYzlkYzA4YTEzYzI3MTQ0NjRhMmZmZmYyNTk0NjRhZGU2MGFjMTc5ZThhMzI3N2Q4OGM2ODgzN2RlYTQwMDc4YjRiODlkNzcxN2JhYzM3ZGI4N2M1YjJiNmMxODNkZmU5ZDQ5N2IzZTQ1OTA1MjZmNDBlMTU2NjRlYjcyY2E0OGRiNDE1MzQy'''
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

    def clean_text(self, text):
        """
        清理文本，只保留纯文本内容
        """
        if not text:
            return ""
        
        # 移除HTML标签和特殊字符
        text = re.sub(r'<[^>]+>', '', text)  # 移除HTML标签
        text = re.sub(r'\[.*?\]', '', text)  # 移除方括号内容（如表情符号）
        text = re.sub(r'\{.*?\}', '', text)  # 移除花括号内容
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)  # 移除URL
        text = re.sub(r'@\w+', '', text)  # 移除@用户名
        text = re.sub(r'\s+', ' ', text)  # 多个空格替换为单个空格
        text = text.strip()
        
        return text

    def get_comment_by_api(self, post_id):
        """
        尝试使用API获取评论（如果可用）
        修复版：使用正确的API端点和参数
        """
        # 尝试使用多个可能的API端点
        api_endpoints = [
            f"https://tieba.baidu.com/p/totalComment?tid={post_id}&fid=1&pn=1&_={int(time.time() * 1000)}",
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
                            print(f"✅ 成功解析到 {len(comments)} 条评论")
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
        
        print("❌ 所有API端点都失败了")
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
                        # 清理评论内容
                        content = self.clean_text(comment.get('content', ''))
                        if content:  # 只添加非空内容
                            comment_info = {
                                'username': comment.get('uname', '匿名用户'),
                                'content': content,
                                'time': comment.get('now_time', ''),
                                'floor': comment.get('floor', '未知楼层'),
                                'post_id': post_id  # 记录来源帖子ID
                            }
                            comments.append(comment_info)
        
        # 格式2: 直接包含评论列表的格式
        elif 'data' in data and 'comment_list' in data['data']:
            if isinstance(data['data']['comment_list'], list):
                for comment in data['data']['comment_list']:
                    # 清理评论内容
                    content = self.clean_text(comment.get('content', ''))
                    if content:  # 只添加非空内容
                        comment_info = {
                            'username': comment.get('uname', '匿名用户'),
                            'content': content,
                            'time': comment.get('now_time', ''),
                            'floor': comment.get('floor', '未知楼层'),
                            'post_id': post_id  # 记录来源帖子ID
                        }
                        comments.append(comment_info)
        
        # 格式3: mobile API格式
        elif 'data' in data and 'post_list' in data['data']:
            for post in data['data']['post_list']:
                if 'content' in post:
                    # 清理评论内容
                    content = self.clean_text(post.get('content', ''))
                    if content:  # 只添加非空内容
                        comment_info = {
                            'username': post.get('author', {}).get('user_name', '匿名用户'),
                            'content': content,
                            'time': post.get('time', ''),
                            'floor': post.get('floor', '未知楼层'),
                            'post_id': post_id  # 记录来源帖子ID
                        }
                        comments.append(comment_info)
        
        # 格式4: pb floor API格式
        elif 'data' in data and 'floor_list' in data['data']:
            for floor in data['data']['floor_list']:
                for sub_post in floor.get('sub_post_list', []):
                    # 清理评论内容
                    content = self.clean_text(sub_post.get('content', ''))
                    if content:  # 只添加非空内容
                        comment_info = {
                            'username': sub_post.get('author', {}).get('name', '匿名用户'),
                            'content': content,
                            'time': sub_post.get('time', ''),
                            'floor': sub_post.get('floor', '未知楼层'),
                            'post_id': post_id  # 记录来源帖子ID
                        }
                        comments.append(comment_info)
        
        return comments

    def save_to_file(self, data, filename="all_comments.json"):
        """
        保存数据到统一文件
        """
        try:
            # 读取现有数据
            existing_data = []
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except FileNotFoundError:
                # 文件不存在，创建空列表
                existing_data = []
            
            # 合并新数据
            existing_data.extend(data)
            
            # 保存到文件
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 数据已追加保存到 {filename} (当前总记录数: {len(existing_data)})")
        except Exception as e:
            print(f"❌ 保存文件失败: {str(e)}")

def main():
    spider = TiebaSpider()
    
    print("=" * 50)
    print("        百度贴吧API评论爬虫 (仅API)        ")
    print("=" * 50)
    print("📝 所有评论将自动保存到 all_comments.json 文件")
    
    all_comments = []  # 存储所有评论
    
    while True:
        post_id = input("\n请输入帖子ID (纯数字，输入'quit'退出): ").strip()
        
        if post_id.lower() == 'quit':
            print("程序退出")
            break
        
        if not post_id or not post_id.isdigit():
            print("❌ 帖子ID必须为纯数字！")
            continue
        
        print(f"\n正在使用API爬取帖子 {post_id} 的评论...")
        
        # 使用API获取评论
        comments = spider.get_comment_by_api(post_id)
        
        if comments:
            print(f"\n✅ 通过API成功获取 {len(comments)} 条评论")
            
            # 显示前5条评论预览
            print(f"\n📋 前5条评论预览:")
            for i, comment in enumerate(comments[:5], 1):
                print(f"  {i}. [{comment['username']}] {comment['content'][:50]}...")
            
            # 自动保存到统一文件
            spider.save_to_file(comments)
            
            # 将评论添加到总列表
            all_comments.extend(comments)
        else:
            print("❌ API方式未能获取到任何评论")
    
    print(f"\n📊 总计获取了 {len(all_comments)} 条评论")
    print("感谢使用！")

if __name__ == '__main__':
    main()