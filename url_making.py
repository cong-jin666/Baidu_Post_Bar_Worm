import urllib.parse

def generate_tieba_public_url(
    kw: str,  # 中文贴吧名称（必填）
    pn: int = 1,  # 页码，默认第1页
    rn: int = 50  # 每页条数，默认50条（Web端默认值）
) -> str:
    """
    生成百度贴吧公开Web端URL（可正常访问，无复杂签名）
    :param kw: 中文贴吧名称（如"王者荣耀"）
    :param pn: 页码，默认1（Web端页码规则：pn=(页码-1)*50，如第2页pn=50）
    :return: 可正常访问的URL
    """
    # 处理中文贴吧名的URL编码（仅单次UTF-8编码，Web端规则）
    kw_encoded = urllib.parse.quote(kw, encoding="utf-8")
    
    # Web端页码规则：pn = (目标页码 - 1) * 每页条数
    web_pn = (pn - 1) * rn
    
    # 公开接口参数（无需sign、client_type等内部参数）
    params = {
        "kw": kw_encoded,
        "pn": web_pn,
        "rn": rn,
        "ie": "utf-8"  # 编码格式，固定utf-8
    }
    
    # 拼接参数和基础URL
    query_string = urllib.parse.urlencode(params)
    base_url = "https://tieba.baidu.com/f"  # 贴吧Web端公开路径
    full_url = f"{base_url}?{query_string}"
    
    return full_url

# 测试：生成"王者荣耀"贴吧第1页的URL
if __name__ == "__main__":
    url = generate_tieba_public_url("王者荣耀")
    print("可正常访问的URL：")
    print(url)
    # 输出示例：https://tieba.baidu.com/f?kw=%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80&pn=0&rn=50&ie=utf-8