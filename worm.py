import requests
import json
import time
import random
import re

class TiebaSpider:
    def __init__(self):
        # -------------------------- 关键配置 --------------------------
        # 替换为你自己的百度贴吧登录Cookie（必须填写）
        self.cookie_str = '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; H_WISE_SIDS=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; H_PS_PSSID=63146_67048_67132_67152_67294_67318_67316_67314_67321_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704_67748_67756; BA_HECTOR=85ak0lag04a005ak2h8h8l2g802ha71ko8lj926; USER_JUMP=-1; ab_sr=1.0.1_ZjJjMWVmODM3MjIzZjY1ZTY0Nzg3ODU3MTczNzNkZTM3NTg2MTc1Mjc5MTRkZGZjODI0OGNjNzFjYzNkNzBmYTAxMGJiYmRjZGRiNmU5OTkwM2Y2YzM3NmYzOGM5NjY2MTU5ZDQ2MDlmMzc1ZGFmYzFlY2IwMGI1N2I4NTk5MTAzODgzZjAzMmM5NDE2ZDc5M2NlMTc2ZTkzNmZmZDczMmUwNjMwZGVjZTZkOGY0NTZlMjM2YTY3NzFjMjk1OWY2; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA'''        # -------------------------------------------------------------
        
        # 请求头（模拟AJAX请求）
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Referer': 'https://tieba.baidu.com/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
            'Host': 'tieba.baidu.com',
            'X-Requested-With': 'XMLHttpRequest',  # 标识AJAX请求
            'Cookie': self.cookie_str
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.session.trust_env = False  # 禁用代理
        self.request_interval = random.uniform(2, 4)  # API请求间隔

    def get_post_comments(self, post_id, page_num=5, tieba_name=""):
        """
        调用贴吧评论API爬取数据（避开动态渲染）
        :param post_id: 帖子ID（必填）
        :param page_num: 爬取页数（可选，默认5）
        :param tieba_name: 贴吧名称（可选）
        :return: 评论列表
        """
        all_comments = []
        show_tieba_name = tieba_name if tieba_name else "未知贴吧"
        print(f'📝 开始爬取 {show_tieba_name} 吧 帖子ID:{post_id} 的评论（最多{page_num}页）')
        print(f'🕒 请求间隔：{self.request_interval:.2f}秒/次')

        for page in range(1, page_num + 1):
            try:
                # 贴吧评论API接口（核心修改）
                api_url = f'https://tieba.baidu.com/p/comment?tid={post_id}&pn={page}&t={int(time.time() * 1000)}'
                
                # 随机延迟
                time.sleep(self.request_interval)
                
                # 发送API请求
                response = self.session.get(
                    api_url,
                    timeout=20,
                    proxies={"http": None, "https": None}
                )

                # 状态码处理
                if response.status_code == 403:
                    print(f'❌ 第{page}页403：Cookie过期/无权限，请重新获取Cookie')
                    break
                elif response.status_code == 404:
                    print(f'❌ 帖子ID:{post_id} 不存在')
                    break
                response.raise_for_status()
                
                # 解析API返回的JSON数据
                try:
                    data = response.json()
                except json.JSONDecodeError:
                    print(f'❌ 第{page}页返回非JSON数据（帖子无评论/接口变更）')
                    break

                # 检查是否有评论数据
                comment_list = data.get('data', {}).get('comment_list', [])
                if not comment_list:
                    print(f'✅ 第{page}页无评论（已爬完所有评论）')
                    break

                # 解析每条评论
                for idx, comment in enumerate(comment_list):
                    # 提取核心信息
                    user_name = comment.get('user_name', '未知用户')
                    publish_time = comment.get('now_time', '未知时间')  # 发布时间
                    comment_content = comment.get('content', '无内容').strip()
                    floor_num = comment.get('floor_num', f'{page}-{idx+1}')  # 楼层

                    comment_info = {
                        'user_name': user_name,
                        'publish_time': publish_time,
                        'comment_floor': f'第{floor_num}楼',
                        'comment_content': comment_content
                    }
                    all_comments.append(comment_info)

                    # 打印预览
                    preview_content = comment_content[:50] + '...' if len(comment_content) > 50 else comment_content
                    print(f'[{publish_time}] {user_name} (第{floor_num}楼): {preview_content}')

                print(f'✅ 第{page}页爬取完成，累计{len(all_comments)}条评论')

            except requests.exceptions.RequestException as e:
                print(f'❌ 请求第{page}页失败: {str(e)[:30]}')
                time.sleep(random.uniform(3, 5))
                continue

        return all_comments

    def save_comments(self, comments, post_id, tieba_name="", keyword=""):
        """保存评论到JSON文件（tieba_name/keyword可选）"""
        date_str = time.strftime("%Y%m%d_%H%M%S")
        filename_parts = ["1044开头"]
        
        if tieba_name:
            filename_parts.append(f'{tieba_name}')
        filename_parts.append(f'帖子{post_id}')
        filename_parts.append(f'评论')
        if keyword:
            filename_parts.append(f'{keyword}')
        
        filename_core = '_'.join(filename_parts)
        filename = f'{filename_core}_{date_str}.json'
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(comments, f, ensure_ascii=False, indent=4)
        
        if comments:
            print(f'\n💾 爬取完成！共{len(all_comments)}条评论已保存至：')
            print(f'   {filename}')

# -------------------------- 运行配置 --------------------------
if __name__ == '__main__':
    spider = TiebaSpider()
    
    # 仅post_id必填，其他可选
    post_id = '10442235427'           # 【必填】目标帖子ID
    page_num = 5                      # 【可选】爬取页数
    tieba_name = ''                   # 【可选】贴吧名称
    keyword = ''                      # 【可选】自定义关键词
    
    # 爬取评论
    all_comments = spider.get_post_comments(
        post_id=post_id,
        page_num=page_num,
        tieba_name=tieba_name
    )
    
    # 保存评论
    if all_comments:
        spider.save_comments(
            comments=all_comments,
            post_id=post_id,
            tieba_name=tieba_name,
            keyword=keyword
        )
    else:
        print('\n📭 未爬取到任何评论，可能原因：')
        print('   1. Cookie无效/已过期（重新获取）')
        print('   2. 帖子本身无评论（手动打开链接验证）')
        print('   3. 帖子已被删除/权限限制')