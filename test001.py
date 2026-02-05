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
        '''prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.managed_default_content_settings.video": 2
        }
        chrome_options.add_experimental_option("prefs", prefs)'''
        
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
        
        # ========== 添加认证相关配置 ==========
        # 启用认证缓存
        chrome_options.add_argument('--auth-server-whitelist=*')
        chrome_options.add_argument('--auth-negotiate-delegate-whitelist=*')
        chrome_options.add_argument('--disable-http-cache')
        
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
H_WISE_SIDS_BFESS=110085_633617_645169_648982_649910_650521_650013_650990_650994_650902_650278_651899_651909_651919_651686_651914_651918_652148_652127_652286_652243_652242_652227_652425_652447; sugstore=1; BAIDUID=4E8AF6261C3EE33328491ED92B089B96:FG=1; BD_UPN=12314753; PSTM=1758444487; BIDUPSID=A712CA5BECA541E7DCFBAED2FBE4B749; BDUSS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BDUSS_BFESS=k3eGo1WWdMWklNNW14N1g0WTZZQk15fnAxMk55VDlMeUhJTHdiTU5wU3Q2cUpwSVFBQUFBJCQAAAAAAAAAAAEAAABbsXuwY25seDEyNzEyNzExAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK1de2mtXXtpam; BAIDUID_BFESS=4E8AF6261C3EE33328491ED92B089B96:FG=1; BAIDU_WISE_UID=wapp_1769704393483_504; __bid_n=19c0a9a0c587456af775b5; RT="z=1&dm=baidu.com&si=b402639a-9139-427c-a859-2dccf29d1eb8&ss=mkznflfs&sl=0&tt=0&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84hez&ul=1hew2&hd=1hezx"; ZFY=lO6hiOozArfEdIFHNJP6:Alban0N6obmn:BYYs8MIL1Ak:C; COOKIE_SESSION=67949_0_2_2_1_4_1_0_2_2_1_0_0_0_0_0_1769704392_0_1769772334%7C2%230_0_1769772334%7C1; BA_HECTOR=a0818k0g0k2ga00405812l2kalak241ko15u526; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_PS_PSSID=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; BDRCVFR[feWj1Vr5u3D]=I67x6TjHwwYf0; BD_CK_SAM=1; PSINO=3; delPer=0; H_PS_645EC=6a84l8ujh5LpMhKVSHhOAya0G%2FZOfYXVVnb6JyFLLnEyRiTniHyu78U3eB04ztwqYnk1; H_WISE_SIDS=63146_67048_67112_67132_67152_67294_67318_67316_67314_67321_67412_67451_67460_67501_67486_67565_67538_67551_67613_67602_67636_67646_67680_67704; ab_sr=1.0.1_MzY2NjlhNDgyZDc3ZDRhYzMwYzU5ZDM4MzZmNjBlNDM2NTkyNTM5YmI3MDkyNDAxOWE5MWFhYzRlODgwNDljZWNlNWJkMjMyYmYxM2NkYjRjOTQwNWY0MjkwMjgzYzVmN2VjZDQ5N2ZlZjVjZjZhNzJlODlmZWQ3MGI2MTQ4NzU3M2RmODk3NWVhNjAzMjA0NDBjNjE1NzYzOTc4MThlNjA1ZTliYjc5OTdlNTk3MDNhYTQyNDRhYzAyODAwYzk5
'''       
        self.hot_kw_list = [
            "王者荣耀"
        ]
        self.page_range = (1, 5)
        self.max_comment_retry = 1  # 设置为1次，即不重试
        self.current_comment_retry = 0

    def generate_random_post_list_url(self):
        """生成随机贴吧列表URL（简化参数，减少风控）"""
        random_kw = random.choice(self.hot_kw_list)
        encoded_kw = urllib.parse.quote(random_kw, encoding='utf-8')
        random_pn = random.randint(*self.page_range)
        # 简化URL，只保留核心参数
        base_url = f"https://tieba.baidu.com/f?kw={encoded_kw}&pn={random_pn}"
        
        print(f"\n生成随机帖子列表URL：{base_url}")
        print(f"随机选择的贴吧：{random_kw}，随机页码：{random_pn}")
        return base_url, random_kw

    def inject_baidu_cookie(self):
        """注入Cookie（优先访问贴吧首页，贴合场景）"""
        try:
            # 首先访问百度主页
            self.driver.get("https://www.baidu.com")
            # 模拟真人等待页面加载
            time.sleep(random.uniform(2, 5))
            
            self.driver.delete_all_cookies()
            print("开始注入Cookie...")
            
            if self.cookie_str:
                # 解析并添加每个cookie项
                cookies = self.cookie_str.split('; ')
                for cookie in cookies:
                    if '=' in cookie:
                        name, value = cookie.split('=', 1)
                        # 尝试不同的域名设置
                        domains = ['.baidu.com', 'www.baidu.com', '.tieba.baidu.com', 'tieba.baidu.com']
                        for domain in domains:
                            try:
                                self.driver.add_cookie({
                                    'name': name,
                                    'value': value,
                                    'domain': domain,
                                    'path': '/',
                                    'httpOnly': False,  # 改为False以允许JavaScript访问
                                    'secure': True,
                                    'sameSite': 'Lax'
                                })
                                break
                            except:
                                continue
                
                print("✅ Cookie注入成功，访问贴吧首页...")
                # 直接访问贴吧首页而不是刷新
                self.driver.get("https://tieba.baidu.com")
                # 延长等待，确保Cookie生效 - 修改为20秒
                time.sleep(20)
                
                # 检查是否仍然需要登录
                current_url = self.driver.current_url
                if "passport.baidu.com" in current_url or "login" in current_url:
                    print("⚠️  仍需登录，可能Cookie无效或已过期")
                    return False
                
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
            
            # 如果Cookie注入失败，直接返回
            if not self.cookie_injected:
                print("❌ Cookie注入失败，无法继续爬取")
                return None
            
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
                    
                    # ========== 检查是否被重定向到登录页面 ==========
                    current_url = self.driver.current_url
                    if "passport.baidu.com" in current_url or "login" in current_url.lower():
                        print("⚠️  被重定向到登录页面，可能Cookie无效")
                        return None
                    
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
            if "passport.baidu.com" in current_url or "verify" in current_url or "login" in current_url.lower():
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

    def parse_comments_new(self, html_content, random_kw, post_title):
        """解析帖子评论"""
        comment_list = []
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 查找帖子标题确认页面是否正常
            title_elem = soup.find('h1', class_='core_title_txt')
            if title_elem:
                actual_title = title_elem.get_text(strip=True)
                print(f"实际帖子标题: {actual_title}")
            else:
                print("⚠️ 未找到帖子标题")
            
            # 优先解析新版评论
            comment_items = soup.find_all('div', class_='comment-item') or \
                            soup.find_all('li', class_='lzl_single_post') or \
                            soup.find_all('div', class_='lzl_single_post')
            
            # 尝试更多可能的评论容器
            if not comment_items:
                # 尝试查找回复楼层
                comment_items = soup.find_all('div', class_='l_post')
                
            if not comment_items:
                print("⚠️  未找到评论，尝试解析主帖评论区")
                main_comment_area = soup.find('div', class_='lzl_main') or soup.find('ul', class_='lzl_content_main')
                if main_comment_area:
                    comment_items = main_comment_area.find_all('li', class_='lzl_single_post')
            
            if not comment_items:
                print("⚠️  未找到任何评论元素，检查页面是否有其他内容")
                # 检查是否有回帖区域
                reply_area = soup.find('div', id='j_p_postlist')
                if reply_area:
                    # 尝试查找帖子回复
                    post_items = reply_area.find_all('div', class_=re.compile(r'l_post.*'))
                    for post_item in post_items:
                        # 提取用户名
                        user_elem = post_item.find('a', class_='p_author_name')
                        user_name = user_elem.get_text(strip=True) if user_elem else "未知用户"
                        
                        # 提取内容
                        content_elem = post_item.find('div', class_=re.compile(r'd_post_content'))
                        content = content_elem.get_text(strip=True) if content_elem else "无内容"
                        
                        # 跳过主题帖（第一个）
                        if content and content != "无内容":
                            # 获取楼层信息
                            floor_elem = post_item.find('li', class_='tail-info')
                            floor = floor_elem.get_text(strip=True) if floor_elem and '楼' in floor_elem.get_text() else "未知楼层"
                            
                            comment_list.append({
                                '贴吧': random_kw,
                                '帖子标题': post_title,
                                '用户名': user_name,
                                '发布时间': "未知时间",
                                '楼层': floor,
                                '评论内容': content
                            })
            
            if not comment_items and not comment_list:
                return []
            
            # 解析评论内容
            for item in comment_items:
                # 用户名
                user_name_elem = item.select_one('a.p_author_name, span.user-name, a.username')
                user_name = user_name_elem.text.strip() if user_name_elem else "未知用户"
                
                # 评论时间
                time_elem = item.select_one('span.lzl_time, span.comment-time, .post-tail .tail-info')
                publish_time = time_elem.text.strip() if time_elem else "未知时间"
                
                # 楼层
                floor_elem = item.select_one('span.lzl_floor, span.floor_num, .post-tail .tail-info')
                floor = floor_elem.text.strip() if floor_elem and '楼' in floor_elem.text else "未知楼层"
                
                # 评论内容
                content_elem = item.select_one('div.lzl_content_main, div.comment-content, div.d_post_content')
                content = content_elem.text.strip() if content_elem else "无内容"
                
                # 过滤空评论
                if content and content != "无内容":
                    comment_list.append({
                        '贴吧': random_kw,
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
    def get_random_post(self, url):
        """获取随机帖子（降低重试频率，减少风控）"""
        max_retry = 1  # 减少重试次数，避免短时间多次请求
        for retry in range(max_retry):
            content = self.fetch_page_content(url)
            if not content:
                print(f"第{retry+1}次获取页面内容失败，重试...")
                url, _ = self.generate_random_post_list_url()
                continue

            post_dict = self.parse_html_content(content)
            if post_dict:
                # 随机选一个帖子
                random_title = random.choice(list(post_dict.keys()))
                random_link = post_dict[random_title]
                print(f"\n✅ 选中随机帖子：")
                print(f"标题: {random_title}")
                print(f"链接: {random_link}")
                
                # 提取帖子ID
                tid_match = re.search(r'/p/(\d+)', random_link)
                tid = tid_match.group(1) if tid_match else None
                return tid, random_title
            else:
                print(f"第{retry+1}次解析未获取到帖子，重试...")
                url, _ = self.generate_random_post_list_url()

        print(f"重试{max_retry}次后仍未获取有效帖子，爬取终止")
        return None, None

    def parse_comments_new(self, html_content, random_kw, post_title):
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
                        '贴吧': random_kw,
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

    def parse_random_comment(self):
        """核心爬取逻辑"""
        self.cookie_injected = False
        # 生成王者荣耀贴吧URL
        random_post_list_url, random_kw = self.generate_random_post_list_url()
        # 获取随机帖子
        tid, post_title = self.get_random_post(random_post_list_url)
        
        if not tid:
            self.driver.quit()
            return False

        # 访问主帖（放弃评论页，减少跳转）
        main_post_url = f"https://tieba.baidu.com/p/{tid}"
        print(f"\n📌 访问目标帖子：{main_post_url}")

        # 获取主帖内容
        comment_content = self.fetch_page_content(main_post_url)
        if not comment_content:
            self.driver.quit()
            return False

        # 解析评论
        comment_list = self.parse_comments_new(comment_content, random_kw, post_title)
        
        # 无评论则直接结束
        if not comment_list:
            print(f"该帖子无评论，停止爬取")
            self.driver.quit()
            return False

        # 保存评论到CSV
        csv_filename = f'贴吧评论_{random_kw}_{tid}.csv'
        try:
            with open(csv_filename, 'w', encoding='utf-8-sig', newline='') as f:
                headers = ['贴吧', '帖子标题', '用户名', '发布时间', '楼层', '评论内容']
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(comment_list)
            print(f"\n🎉 爬取成功！评论已保存到：{csv_filename}")
            print(f"📊 共爬取 {len(comment_list)} 条评论")
            # 打印前2条评论预览
            for i, c in enumerate(comment_list[:2], 1):
                print(f"{i}. {c['用户名']}：{c['评论内容'][:50]}...")
        except Exception as e:
            print(f"保存CSV失败：{e}")

        # 关闭驱动
        self.driver.quit()
        return True

    def __del__(self):
        """确保驱动关闭"""
        try:
            self.driver.quit()
        except:
            pass


def main():
    """主函数"""
    print("========== 百度贴吧评论爬取工具 ==========")
    print("⚠️  请确保：1.已更换手机热点 2.已更新有效Cookie 3.关闭代理/VPN")
    time.sleep(2)
    try:
        parser = TiebaRandomCommentParser()
        success = parser.parse_random_comment()
        if success:
            print("\n✅ 爬取任务全部完成！")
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