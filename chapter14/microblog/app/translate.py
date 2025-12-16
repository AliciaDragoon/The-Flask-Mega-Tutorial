import requests
from flask_babel import _
from app import app


def translate(text, source_language, dest_language):
    """
        使用微软翻译 API 翻译文本
        将要翻译的文本以及源语言和目标语言代码作为参数，
        返回一个包含翻译后文本的字符串
    """
    if 'MS_TRANSLATOR_KEY' not in app.config or \
            not app.config['MS_TRANSLATOR_KEY']:
        # 如果未定义密钥，则返回错误。该错误也是一个字符串，因此从外部看，这将看起来像是翻译后的文本。
        return _('Error: the translation service is not configured.')
    auth = {
        'Ocp-Apim-Subscription-Key': app.config['MS_TRANSLATOR_KEY'],
        'Ocp-Apim-Subscription-Region': 'westus'
    }
    r = requests.post(
        'https://api.cognitive.microsofttranslator.com/translate?api-version=3.0&from={}&to={}'.format(
            source_language, dest_language),  # 翻译端点的路径是/translate
        headers=auth,
        json=[{'Text': text}]  # 需要翻译的文本需以JSON格式置于请求主体中，格式为 {"Text": "the text to translate here"}
    )
    if r.status_code != 200:
        return _('Error: the translation service failed.')
    return r.json()[0]['translations'][0]['text']
