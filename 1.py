import json
import csv
import re
import urllib.request
from bs4 import BeautifulSoup, Comment
 
 
class TiebaCombinedParser:
    def __init__(self):
        self.headers = {
            'User-Agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
 
            "Cookie": '''H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; TIEBA_NEW_PC=1; TIEBAUID=010f689d0d92abad392d6997; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; H_PS_PSSID=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; BA_HECTOR=a0818k0g0k2ga00405812l2kalak241ko15u526; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_WISE_SIDS=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; STOKEN=8ddb753604a54c30fbe92a863f7eb4c59fb2ca3659ccf40a39c6431f3e46f202; Hm_lvt_292b2e1608b0823c1cb6beef7243ef34=1769690676,1770035185; USER_JUMP=-1; TIEBA_SID=H4sIAAAAAAAAA9MFAPiz3ZcBAAAA; ab_sr=1.0.1_MzY0YjNhZGNlYTBiNzI3NzRjZGJlYjg2MDk5ZGY5MmY1Mzc4OGU0MmZiYjg2YjBmMTQ5MjVmZGVjNTFmODAyNzViYTA3NTIzMzIyOTk5Yzg4ODMwMWVhZGEyNTUwODkyNTdhNGU3YTEyOTkyYzU4NTlhNDQ2NDhiOGIyYjkxMjYzN2RhNzc5OTk0NDQwN2EyNDU4OWI2NWZiNDQwZGU5NTk0ZjYyY2UxZTk4NDk1YzRkNGY2MmE2ZDhkNzQ0OWUx'''
 
        }
 
    def fetch_page_content(self, url):
        """获取网页内容"""
        try:
            request = urllib.request.Request(url, headers=self.headers)
            response = urllib.request.urlopen(request)
            return response.read().decode('utf-8')
        except Exception as e:
            print(f"获取网页内容时出错: {e}")
            return None
 
    def parse_html_content(self, html_content):
        """解析HTML内容，提取标题和链接"""
        post_dict = {}
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
 
            # 查找帖子列表区域
            pagelet = soup.find('code', id='pagelet_html_frs-list/pagelet/thread_list')
            if not pagelet:
                print("未找到帖子列表区域")
                return post_dict
 
            # 提取注释内容
            comments = pagelet.find_all(string=lambda text: isinstance(text, Comment))
            if not comments:
                print("未找到注释内容")
                return post_dict
 
            # 解析注释中的HTML内容
            post_soup = BeautifulSoup(comments[0], 'html.parser')
 
            # 提取标题和链接
            for li in post_soup.select('li.j_thread_list'):
                a_tag = li.select_one('a.j_th_tit')
                if a_tag:
                    title = a_tag.text.strip()
                    link = a_tag.get('href', '')
                    if link and not link.startswith('http'):
                        link = 'https://tieba.baidu.com' + link
                    post_dict[title] = link
        except Exception as e:
            print(f"解析HTML内容时出错: {e}")
        return post_dict
 
    def clean_and_parse_json(self, content):
        """清理并解析JSON内容"""
        if not content:
            return None
 
        # 提取JSON部分
        json_start = content.find('{')
        json_end = content.rfind('}') + 1
 
        if json_start == -1 or json_end == 0:
            print("未找到有效的JSON结构")
            return None
 
        json_content = content[json_start:json_end]
        json_content = re.sub(r'[\x00-\x1f\x7f]', '', json_content)  # 移除控制字符
 
        try:
            return json.loads(json_content)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
 
    def extract_posts_from_json(self, data):
        """从JSON数据中提取标题和链接"""
        post_dict = {}
 
        if not data:
            return post_dict
 
        try:
            feed_list = data.get('page_data', {}).get('feed_list', [])
 
            for feed_item in feed_list:
                feed = feed_item.get('feed', {})
                title = ""
                thread_id = ""
 
                # 遍历组件提取标题和线程ID
                for component in feed.get('components', []):
                    if component.get('component') == 'feed_title':
                        title_data = component.get('feed_title', {}).get('data', [])
                        title = ''.join(item.get('text_info', {}).get('text', '') for item in title_data)
                    elif component.get('component') == 'feed_social':
                        thread_id = component.get('feed_social', {}).get('tid', '')
 
                if title and thread_id:
                    post_dict[title] = f"https://tieba.baidu.com/p/{thread_id}"
        except Exception as e:
            print(f"提取数据时出错: {e}")
 
        return post_dict
 
    def save_to_csv(self, post_dict, csv_filename='combined_posts.csv'):
        """将提取的标题和链接保存到CSV文件"""
        try:
            with open(csv_filename, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['标题', '链接'])
                writer.writerows(post_dict.items())
            print(f"数据已成功保存到 {csv_filename} 文件中！")
            return True
        except Exception as e:
            print(f"保存CSV文件时出错: {e}")
            return False
 
    def is_json_response(self, content):
        """判断内容是否为JSON格式"""
        return '{' in content and '}' in content and ('page_data' in content or 'feed_list' in content)
 
    def parse_from_url(self, url, output_file='combined_posts.csv'):
        """从指定URL获取内容并解析"""
        print(f"开始从URL解析百度贴吧数据: {url}")
 
        content = self.fetch_page_content(url)
        if not content:
            print("无法获取页面内容，程序退出")
            return False
 
        # 根据内容类型选择解析方法
        if self.is_json_response(content):
            print("检测到JSON格式响应，使用JSON解析器")
            data = self.clean_and_parse_json(content)
            post_dict = self.extract_posts_from_json(data) if data else {}
        else:
            print("检测到HTML格式响应，使用HTML解析器")
            post_dict = self.parse_html_content(content)
 
        # 输出并保存结果
        if post_dict:
            print(f"\n成功提取到 {len(post_dict)} 条帖子信息：")
            for i, (title, link) in enumerate(post_dict.items(), 1):
                print(f"{i}. 标题: {title}, 链接: {link}")
 
            return self.save_to_csv(post_dict, output_file)
        else:
            print("未能提取到任何帖子信息")
            return False
 
 
def main():
    parser = TiebaCombinedParser()
 
    # 示例URL
    url = "https://tieba.baidu.com/c/f/frs/wise?sign=db8c82337fef5483617e8b4fc8ae13bf&_client_type=2&_client_version=12.77.0&subapp_type=newwise&kw=%25E7%25A6%258F%25E5%25BB%25BA%25E8%2588%25B9%25E6%2594%25BF%25E4%25BA%25A4%25E9%2580%259A%25E5%25AD%25A6%25E9%2599%25A2&pn=1&sort_type=0&is_newfrs=1&is_newfeed=1&rn=30&rn_need=10&model=Nexus%205&scr_w=824&scr_h=799"
 
    parser.parse_from_url(url)
 
 
if __name__ == "__main__":
    main()