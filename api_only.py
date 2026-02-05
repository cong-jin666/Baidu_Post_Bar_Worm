import requests
import json
import time
import random

class TiebaApiSpider:
    def __init__(self):
        # 使用你之前的Cookie
        self.cookie = '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; H_WISE_SIDS=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; H_PS_PSSID=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BA_HECTOR=85ak0lag04a005ak2h8h8l2g802ha71ko8lj926; USER_JUMP=-1; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA; ab_sr=1.0.1_MTAxMzdhMzc5Nzg3N2MwNjM1MzcxNTMxNTZmYjhkOTA1YmFlMzI5OTRjZTA5MWM1ZjQ4NWI5NjhjZTBjNzhkMmQzYTZhZDc5YTkzYjcxOTg4ZDE2OTFkMmU5MzJmYTZkYzE0NTE2ZDZhN2Q5MjFlMDM3ZmU4NzU0ZGQxMzljMTZkNGM2YWMyODQ5NmQ0YzMzZDQwYzg1MDcwYjEyMmMxNDAyY2FiYjUwM2M3YjNkY2QxM2Q1ZDI2Y2Q0OTMyYWJkMjIzNDVjMDZjMDJmNTZmYTBlMjcwMjkyZjc0MjY2MDZmYjZkYjdlNTUxNDljMGY5NGI3OTQ2NDMxZjQxYmMzOQ=='''
        
        # 设置请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Cookie': self.cookie,
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'X-Requested-With': 'XMLHttpRequest',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        
        # 创建会话
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_comments_by_api(self, post_id, max_pages=10):
        """
        仅通过API爬取帖子评论
        :param post_id: 帖子ID
        :param max_pages: 最大爬取页数
        :return: 所有评论列表
        """
        all_comments = []
        page = 1
        
        # API端点列表（按优先级排序）
        api_templates = [
            f"https://tieba.baidu.com/p/totalComment?tid={{tid}}&fid=1&pn={{page}}&_={{timestamp}}",
            f"https://tieba.baidu.com/mbapi/pb/comments?tid={{tid}}&pn={{page}}&see_lz=0&fid=1&_={{timestamp}}",
            f"https://tiebac.baidu.com/c/f/pb/floor?kz={{tid}}&pn={{page}}&fid=1&_={{timestamp}}"
        ]
        
        while page <= max_pages:
            print(f"\n正在获取第{page}页评论...")
            comments_found = False
            
            for api_template in api_templates:
                try:
                    # 构建API URL
                    timestamp = int(time.time() * 1000)
                    api_url = api_template.format(tid=post_id, page=page, timestamp=timestamp)
                    
                    # 设置Referer
                    temp_headers = self.headers.copy()
                    temp_headers['Referer'] = f'https://tieba.baidu.com/p/{post_id}'
                    
                    # 发送请求
                    response = self.session.get(
                        api_url, 
                        headers=temp_headers,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # 解析评论数据
                        page_comments = self._parse_api_response(data)
                        
                        if page_comments:
                            all_comments.extend(page_comments)
                            print(f"  ✅ 通过API端点获取到 {len(page_comments)} 条评论")
                            comments_found = True
                            break  # 找到可用的API端点，不再尝试其他
                        else:
                            print(f"  ❌ 当前API端点未返回有效评论数据")
                    else:
                        print(f"  ❌ API请求失败，状态码: {response.status_code}")
                        
                except json.JSONDecodeError:
                    print(f"  ❌ API响应不是有效的JSON格式")
                    continue
                except Exception as e:
                    print(f"  ❌ API请求异常: {str(e)}")
                    continue
            
            # 如果当前页没有获取到评论，停止爬取
            if not comments_found:
                print(f"第{page}页未能获取到评论，停止爬取")
                break
            
            page += 1
            time.sleep(random.uniform(1, 3))  # 防止请求过快
        
        # 去重（基于内容和用户名）
        unique_comments = []
        seen = set()
        for comment in all_comments:
            key = (comment['username'], comment['content'], comment['floor'])
            if key not in seen:
                seen.add(key)
                unique_comments.append(comment)
        
        print(f"\n爬取完成！共获取到 {len(unique_comments)} 条唯一评论")
        return unique_comments

    def _parse_api_response(self, data):
        """
        解析不同格式的API响应数据
        """
        comments = []
        
        # 格式1: totalComment API格式
        if 'data' in data and 'comment_list' in data['data']:
            comment_list = data['data']['comment_list']
            if isinstance(comment_list, dict):
                for key in comment_list:
                    if 'comment_info' in comment_list[key]:
                        for comment in comment_list[key]['comment_info']:
                            comments.append({
                                'username': comment.get('uname', '匿名用户'),
                                'content': comment.get('content', '').strip(),
                                'time': comment.get('now_time', ''),
                                'floor': str(comment.get('floor', '未知楼层'))
                            })
            elif isinstance(comment_list, list):
                for comment in comment_list:
                    comments.append({
                        'username': comment.get('uname', '匿名用户'),
                        'content': comment.get('content', '').strip(),
                        'time': comment.get('now_time', ''),
                        'floor': str(comment.get('floor', '未知楼层'))
                    })
        
        # 格式2: mobile API格式
        elif 'data' in data and 'post_list' in data['data']:
            for post in data['data']['post_list']:
                if 'content' in post:
                    comments.append({
                        'username': post.get('author', {}).get('user_name', '匿名用户'),
                        'content': post.get('content', '').strip(),
                        'time': post.get('time', ''),
                        'floor': str(post.get('floor', '未知楼层'))
                    })
        
        # 格式3: pb floor API格式
        elif 'data' in data and 'floor_list' in data['data']:
            for floor in data['data']['floor_list']:
                for sub_post in floor.get('sub_post_list', []):
                    comments.append({
                        'username': sub_post.get('author', {}).get('name', '匿名用户'),
                        'content': sub_post.get('content', '').strip(),
                        'time': sub_post.get('time', ''),
                        'floor': str(sub_post.get('floor', '未知楼层'))
                    })
        
        # 过滤空内容
        comments = [c for c in comments if c['content'] and len(c['content']) > 0]
        
        return comments

    def save_comments(self, comments, post_id):
        """
        保存评论到JSON文件
        """
        filename = f"tieba_comments_{post_id}.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'post_id': post_id,
                    'comment_count': len(comments),
                    'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'comments': comments
                }, f, ensure_ascii=False, indent=2)
            print(f"✅ 评论已保存到文件: {filename}")
            return True
        except Exception as e:
            print(f"❌ 保存文件失败: {str(e)}")
            return False

def main():
    """
    主函数 - 仅通过API爬取贴吧评论
    """
    print("=" * 50)
    print("      百度贴吧API评论爬虫")
    print("=" * 50)
    
    # 创建爬虫实例
    spider = TiebaApiSpider()
    
    # 获取用户输入
    post_id = input("\n请输入要爬取的帖子ID: ").strip()
    if not post_id or not post_id.isdigit():
        print("❌ 无效的帖子ID，请输入数字！")
        return
    
    # 设置最大爬取页数
    max_pages_input = input("请输入最大爬取页数（默认10）: ").strip()
    max_pages = int(max_pages_input) if max_pages_input.isdigit() else 10
    
    # 开始爬取
    print(f"\n开始爬取帖子 {post_id} 的评论（最大{max_pages}页）...")
    comments = spider.get_comments_by_api(post_id, max_pages)
    
    # 保存结果
    if comments:
        # 显示前5条评论预览
        print("\n📝 评论预览（前5条）:")
        for i, comment in enumerate(comments[:5], 1):
            print(f"{i}. [{comment['floor']}楼] {comment['username']}: {comment['content'][:100]}")
        
        # 保存到文件
        spider.save_comments(comments, post_id)
    else:
        print("\n❌ 未能获取到任何评论数据")

if __name__ == '__main__':
    main()