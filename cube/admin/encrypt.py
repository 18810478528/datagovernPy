# -*- coding: utf-8 -*-
import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Util.Padding import unpad


AES_SECRET_KEY = 'senmanticcubeeee'
IV = "qqqqqqqqqqqqqqqq"
BS = len(AES_SECRET_KEY)


class AESEncrypt(object):
    """ aes加解密
    attr：
        key：密钥
        mode：MODE_CBC
    """
    def __init__(self):
        self.key = AES_SECRET_KEY
        self.mode = AES.MODE_CBC

    def encrypt(self, text):
        """加密函数
        :param text: 需加密的字符串
        :return: 加密后的字符串，用base64编码
        """
        cryptor = AES.new(self.key.encode("utf8"), self.mode, IV.encode("utf8"))
        ciphertext = cryptor.encrypt(pad(text.encode(), 16, style='pkcs7'))
        return base64.b64encode(ciphertext).decode()

    def decrypt(self, text):
        """解密函数
        :param text: 加密后的字符串
        :return: 解密后的字符串
        """
        decode = base64.b64decode(text)
        cryptor = AES.new(self.key.encode("utf8"), self.mode, IV.encode("utf8"))
        plain_text = cryptor.decrypt(decode)
        return unpad(plain_text, 16, 'pkcs7').decode()


if __name__ == '__main__':
    aes_encrypt = AESEncrypt()
    str1 = "Nk4P58oovwEGaACoXNDXVHiwIuhjFLBUvztUXV48KbLcXKkT8EpgEoDJ8uxZzMU44gRWBQ2BdIkMosaiY2c6TRzMOR+kf/WKzZKP+h6kU9Y/YsUhf2PhgZ+yK6jzL+ELkE5hHTsawWHnjmA0APEktu3cx3GiguLo2Mb9GaCr1YBNfCX8QQrsi7GBMkDb2z4ghMyGXpVXU3lTZ/i7M/kzblMW0ratx8k8wNF3hvV5ajVzsDU/Kg5U0HQUi8ZoT2tDS4MlD+JFwT9mvgJkMJ/L1JhccLkxklZ4sDOYKNyaq+ifhkLeHXBg1+KNXaKKugxbbgB8gNCg6Ot/IXROkfkv8WfnwfEsvCrAnfkFMURqZFH9ZjAFGbvC0wg5TyI20pr2D5H9Lb+E9U3yBbt6j4CJ1Ir3tNwO5M994UTOVCHWs7Y="

    d = aes_encrypt.decrypt(str1)
    print(d)

