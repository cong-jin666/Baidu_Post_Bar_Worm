import json
import csv
import re
import random
import time
import urllib.parse
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException


class TiebaRandomCommentParser:
    def __init__(self):
        chrome_options = Options()
        # ========== 核心反反爬配置（隐藏Selenium特征） ==========
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        # 模拟真人窗口大小
        chrome_options.add_argument('--window-size=1920,1080')
        # 禁用图片/视频加载（减少请求，降低风控）
        prefs = {
            #"profile.managed_default_content_settings.images": 2,
            "profile.managed_default_content_settings.video": 2
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # ========== 网络适配配置 ==========
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        # 彻底关闭SSL验证（解决SSL报错）
        chrome_options.add_argument('--ignore-certificate-errors-spki-list')
        chrome_options.add_argument('--ignore-ssl-errors')
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--allow-running-insecure-content')
        chrome_options.add_argument('--disable-web-security')
        # 禁用P2P（消除stun域名解析错误日志）
        chrome_options.add_argument('--disable-webrtc')
        chrome_options.add_argument('--disable-p2p-api')
        
        # ========== 模拟真人UA和语言 ==========
        chrome_options.add_argument('--lang=zh-CN,zh;q=0.9')
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
        )

        # 初始化驱动
        self.driver = webdriver.Chrome(options=chrome_options)
        # 大幅延长超时，适配慢网络/风控加载
        self.driver.implicitly_wait(30)
        self.driver.set_page_load_timeout(60)
        self.driver.set_script_timeout(60)

        # ========== 自定义配置 ==========
        # 替换为你的百度贴吧有效Cookie（必须更新！）
        self.cookie_str = '''
H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; H_PS_PSSID=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; BA_HECTOR=a0818k0g0k2ga00405812l2kalak241ko15u526; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_WISE_SIDS=63146_67048_67112_67132_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680; ab_sr=1.0.1_ZmZjY2QzM2MxNTEwYjg5MWM0MWYzZTljYWMzZmZhMWUwNTZlMzkxNzQ2MTkxZDgxZWY1NWY4YWMzNmY1NjNhZGM2YzZmZjYyODQyZWRhNTQ5NjBlZTMwYjA2YjQ0ZDZmNjVjZGM3ODE2ZGQyZjc4MWZlZDFmN2UwZmM2MTQxYjJhMDUzNmVjNzhlZTUyY2E1NTk5MDc3ZDdjYzJkN2ZmYTE2ZmUzYWQ1MjM0ODg1YTcxODQ0ZThhY2EzNDk2ZDNm'''       
        self.target_kw = "王者荣耀"
        self.target_page = 0  # 第一页
        self.max_comment_retry = 1  # 设置为1次，即不重试
        self.current_comment_retry = 0

    def generate_target_post_list_url(self):
        """生成目标贴吧列表URL"""
        encoded_kw = urllib.parse.quote(self.target_kw, encoding='utf-8')
        # 简化URL，只保留核心参数
        base_url = f"https://tieba.baidu.com/f?kw=王者荣耀&pn=1"
        
        print(f"\nURL：{base_url}")
        return base_url
    def inject_baidu_cookie(self):
        """注入Cookie（优先访问贴吧首页，贴合场景）"""
        try:
            self.driver.get("https://tieba.baidu.com")
            # 模拟真人等待页面加载
            time.sleep(random.uniform(2, 5))
            
            self.driver.delete_all_cookies()
            print("开始注入Cookie...")
            
            if self.cookie_str:
                for cookie in self.cookie_str.split('; '):
                    if '=' in cookie:
                        name, value = cookie.split('=', 1)
                        self.driver.add_cookie({
                            'name': name,
                            'value': value,
                            'domain': '.baidu.com',
                            'path': '/',
                            'httpOnly': True,
                            'secure': False,
                            'sameSite': 'Lax'
                        })
                print("✅ Cookie注入成功，刷新贴吧首页...")
                self.driver.refresh()
                # 延长等待，确保Cookie生效
                time.sleep(random.uniform(3, 6))
                return True
            else:
                print("⚠️  未配置Cookie，请先填写有效的百度Cookie！")
                return False
        except Exception as e:
            print(f"Cookie注入失败：{e}")
            return False

    def fetch_page_content(self, url):
        """获取页面内容（添加真人操作模拟）"""
        try:
            # 先注入Cookie
            if not hasattr(self, 'cookie_injected') or not self.cookie_injected:
                self.cookie_injected = self.inject_baidu_cookie()
            
            # ========== 模拟真人：访问前随机延迟 ==========
            random_sleep = random.uniform(3, 8)
            print(f"模拟真人浏览，延迟{random_sleep:.1f}秒...")
            time.sleep(random_sleep)
            
            # 重试访问页面
            retry_count = 0
            max_retry = 0
            while retry_count < max_retry:
                try:
                    self.driver.get(url)
                    print(f"正在访问：{url}")
                    
                    # ========== 模拟真人：滚动页面 ==========
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                    time.sleep(random.uniform(2, 4))
                    
                    # 等待核心元素加载（新版贴吧帖子列表容器）
                    WebDriverWait(self.driver, 40).until(
                        EC.presence_of_element_located((By.CLASS_NAME, "thread_list_wrapper"))
                    )
                    # 最终等待，确保动态内容渲染完成
                    time.sleep(random.uniform(4, 7))
                    break
                except TimeoutException:
                    retry_count += 1
                    print(f"页面加载超时，第{retry_count}次重试...")
                    self.driver.refresh()
                    time.sleep(random.uniform(3, 5))
            
            # 检查是否触发风控/登录
            current_url = self.driver.current_url
            if "passport.baidu.com" in current_url or "verify" in current_url:
                print("⚠️  触发百度风控/登录验证！请更换IP或更新Cookie！")
                print(f"当前页面标题：{self.driver.title}")
                return None
            
            # 获取页面源码并调试
            page_source = self.driver.page_source
            print(f"页面加载完成，长度：{len(page_source)} 字符")
            # 打印页面前500字符，快速验证是否为正常贴吧页面
            print(f"页面预览：{page_source[:500]}")
            return page_source
        except (TimeoutException, WebDriverException) as e:
            print(f"获取网页内容时出错: {e}")
            return None
        except Exception as e:
            print(f"未知错误：{e}")
            return None

    def parse_html_content(self, html_content):
        """解析页面内容（修复text→string警告）"""
        post_dict = {}
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 优先解析新版贴吧帖子列表
            thread_wrapper = soup.find('div', class_='thread_list_wrapper')
            if thread_wrapper:
                post_items = thread_wrapper.find_all('li', class_='j_thread_list')
            else:
                # 兼容旧版贴吧
                thread_wrapper = soup.find('ul', id='thread_list')
                post_items = thread_wrapper.find_all('li', class_='j_thread_list') if thread_wrapper else []

            # 正常解析帖子
            if post_items:
                for item in post_items:
                    a_tag = item.select_one('a.j_th_tit')
                    if a_tag and a_tag.text.strip():
                        title = a_tag.text.strip()
                        link = a_tag.get('href', '')
                        if not link.startswith('http'):
                            link = 'https://tieba.baidu.com' + link
                        post_dict[title] = link
            else:
                # 兜底解析：提取所有带帖子ID的链接（修复text→string警告）
                print("❌ 未找到标准帖子列表，尝试兜底解析...")
                all_a_tags = soup.find_all('a', href=re.compile(r'/p/\d+'), string=True)
                for a in all_a_tags:
                    title = a.text.strip()
                    link = a.get('href', '')
                    # 过滤空/过短标题（排除无效链接）
                    if title and len(title) > 2 and link:
                        if not link.startswith('http'):
                            link = 'https://tieba.baidu.com' + link
                        post_dict[title] = link

            print(f"✅ 解析到 {len(post_dict)} 条帖子")
            return post_dict
        except Exception as e:
            print(f"解析HTML内容时出错: {e}")
            return post_dict

    def get_target_posts(self):
        """获取目标贴吧的帖子列表"""
        target_url = self.generate_target_post_list_url()
        content = self.fetch_page_content(target_url)
        
        if content:
            posts = self.parse_html_content(content)
            return posts, content
        else:
            return {}, None

    def parse_comments_new(self, html_content, target_kw, post_title):
        """解析帖子评论"""
        comment_list = []
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 优先解析新版评论
            comment_items = soup.find_all('div', class_='comment-item') or \
                            soup.find_all('li', class_='lzl_single_post')
            
            if not comment_items:
                print("⚠️  未找到评论，尝试解析主帖评论区")
                main_comment_area = soup.find('div', class_='lzl_main')
                if main_comment_area:
                    comment_items = main_comment_area.find_all('li', class_='lzl_single_post')
            
            if not comment_items:
                return []
            
            # 解析评论内容
            for item in comment_items:
                # 用户名
                user_name_elem = item.select_one('a.p_author_name, span.user-name')
                user_name = user_name_elem.text.strip() if user_name_elem else "未知用户"
                
                # 评论时间
                time_elem = item.select_one('span.lzl_time, span.comment-time')
                publish_time = time_elem.text.strip() if time_elem else "未知时间"
                
                # 楼层
                floor_elem = item.select_one('span.lzl_floor, span.floor_num')
                floor = floor_elem.text.strip() if floor_elem else "未知楼层"
                
                # 评论内容
                content_elem = item.select_one('div.lzl_content_main, div.comment-content')
                content = content_elem.text.strip() if content_elem else "无内容"
                
                # 过滤空评论
                if content and content != "无内容":
                    comment_list.append({
                        '贴吧': target_kw,
                        '帖子标题': post_title,
                        '用户名': user_name,
                        '发布时间': publish_time,
                        '楼层': floor,
                        '评论内容': content
                    })
            
            print(f"✅ 解析到 {len(comment_list)} 条有效评论")
        except Exception as e:
            print(f"解析评论时出错: {e}")
        return comment_list

    def parse_target_posts(self):
        """核心爬取逻辑 - 专门爬取目标贴吧"""
        self.cookie_injected = False
        # 生成目标贴吧URL
        target_url = self.generate_target_post_list_url()
        
        # 获取帖子列表和页面内容
        posts, page_content = self.get_target_posts()
        
        if not posts:
            print("未能获取到帖子列表")
            self.driver.quit()
            return None, None

        # 返回帖子列表和页面内容
        print(f"获取到 {len(posts)} 个帖子:")
        for title, link in posts.items():
            print(f"- {title}: {link}")
        
        # 将页面内容转换为JSON格式
        result_json = {
            "target_forum": self.target_kw,
            "page_number": self.target_page + 1,
            "total_posts": len(posts),
            "posts": [{"title": title, "link": link} for title, link in posts.items()],
            "html_content": page_content
        }
        
        self.driver.quit()
        return result_json, page_content

    def __del__(self):
        """确保驱动关闭"""
        try:
            self.driver.quit()
        except:
            pass


def main():
    """主函数"""

    time.sleep(2)
    try:
        parser = TiebaRandomCommentParser()
        result_json, html_content = parser.parse_target_posts()
        if result_json:
            print("\n✅ 爬取任务完成！以下是结果：")
            
            # 输出JSON格式数据
            print("\n--- JSON格式数据 ---")
            print(json.dumps(result_json, ensure_ascii=False, indent=2))
            
            # 输出HTML内容（部分）
            print("\n--- HTML内容（前1000字符） ---")
            if html_content:
                print(html_content[:1000])
                print("...\n")
        else:
            print("\n❌ 爬取任务失败，请检查网络/Cookie后重试！")
    except Exception as e:
        print(f"\n程序异常崩溃：{e}")
        try:
            parser.driver.quit()
        except:
            pass


if __name__ == "__main__":
    main()