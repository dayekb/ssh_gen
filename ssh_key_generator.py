#!/usr/bin/env python3
"""
SSH Key Generator - Генератор SSH ключей
Поддерживает RSA, ED25519, ECDSA ключи с настраиваемыми параметрами
"""

import os
import sys
import argparse
import getpass
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ed25519, ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


class SSHKeyGenerator:
    """Класс для генерации SSH ключей различных типов"""
    
    def __init__(self):
        self.supported_types = ['rsa', 'ed25519', 'ecdsa']
        self.ec_curves = ['P-256', 'P-384', 'P-521']
    
    def generate_rsa_key(self, key_size=2048):
        """Генерация RSA ключа"""
        print(f"Генерация RSA ключа размером {key_size} бит...")
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        return private_key
    
    def generate_ed25519_key(self):
        """Генерация ED25519 ключа"""
        print("Генерация ED25519 ключа...")
        private_key = ed25519.Ed25519PrivateKey.generate()
        return private_key
    
    def generate_ecdsa_key(self, curve_name='P-256'):
        """Генерация ECDSA ключа"""
        print(f"Генерация ECDSA ключа с кривой {curve_name}...")
        curve_map = {
            'P-256': ec.SECP256R1(),
            'P-384': ec.SECP384R1(),
            'P-521': ec.SECP521R1()
        }
        private_key = ec.generate_private_key(
            curve_map[curve_name],
            backend=default_backend()
        )
        return private_key
    
    def save_private_key(self, private_key, filename, passphrase=None):
        """Сохранение приватного ключа в файл"""
        encryption_algorithm = serialization.NoEncryption()
        if passphrase:
            encryption_algorithm = serialization.BestAvailableEncryption(
                passphrase.encode('utf-8')
            )
        
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.OpenSSH,
            encryption_algorithm=encryption_algorithm
        )
        
        with open(filename, 'wb') as f:
            f.write(pem)
        
        print(f"Приватный ключ сохранен в: {filename}")
    
    def save_public_key(self, private_key, filename, key_type):
        """Сохранение публичного ключа в файл"""
        public_key = private_key.public_key()
        
        # Используем встроенное форматирование SSH ключей
        ssh_public_key = public_key.public_bytes(
            encoding=serialization.Encoding.OpenSSH,
            format=serialization.PublicFormat.OpenSSH
        ).decode('utf-8')
        
        with open(filename, 'w') as f:
            f.write(ssh_public_key + '\n')
        
        print(f"Публичный ключ сохранен в: {filename}")
        print(f"Публичный ключ для добавления в authorized_keys:")
        print(ssh_public_key.strip())
    
    
    def generate_key_pair(self, key_type, key_size=None, curve_name=None, 
                         private_key_file=None, public_key_file=None, 
                         passphrase=None, comment=None):
        """Генерация пары SSH ключей"""
        
        if key_type not in self.supported_types:
            raise ValueError(f"Неподдерживаемый тип ключа: {key_type}. "
                           f"Поддерживаемые типы: {', '.join(self.supported_types)}")
        
        # Генерация приватного ключа
        if key_type == 'rsa':
            if not key_size:
                key_size = 2048
            private_key = self.generate_rsa_key(key_size)
        elif key_type == 'ed25519':
            private_key = self.generate_ed25519_key()
        elif key_type == 'ecdsa':
            if not curve_name:
                curve_name = 'P-256'
            if curve_name not in self.ec_curves:
                raise ValueError(f"Неподдерживаемая кривая: {curve_name}. "
                               f"Поддерживаемые кривые: {', '.join(self.ec_curves)}")
            private_key = self.generate_ecdsa_key(curve_name)
        
        # Определение имен файлов
        if not private_key_file:
            private_key_file = f"id_{key_type}"
        if not public_key_file:
            public_key_file = f"id_{key_type}.pub"
        
        # Сохранение ключей
        self.save_private_key(private_key, private_key_file, passphrase)
        self.save_public_key(private_key, public_key_file, key_type)
        
        # Установка правильных прав доступа для приватного ключа
        os.chmod(private_key_file, 0o600)
        
        print(f"\n✅ Пара SSH ключей успешно сгенерирована!")
        print(f"Тип ключа: {key_type.upper()}")
        if key_type == 'rsa':
            print(f"Размер ключа: {key_size} бит")
        elif key_type == 'ecdsa':
            print(f"Кривая: {curve_name}")
        print(f"Приватный ключ: {private_key_file}")
        print(f"Публичный ключ: {public_key_file}")


def main():
    """Основная функция CLI"""
    parser = argparse.ArgumentParser(
        description="SSH Key Generator - Генератор SSH ключей",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python ssh_key_generator.py --type rsa --size 4096
  python ssh_key_generator.py --type ed25519
  python ssh_key_generator.py --type ecdsa --curve P-384
  python ssh_key_generator.py --type rsa --passphrase
        """
    )
    
    parser.add_argument(
        '--type', '-t',
        choices=['rsa', 'ed25519', 'ecdsa'],
        default='ed25519',
        help='Тип SSH ключа (по умолчанию: ed25519)'
    )
    
    parser.add_argument(
        '--size', '-s',
        type=int,
        choices=[1024, 2048, 3072, 4096],
        help='Размер RSA ключа в битах (1024, 2048, 3072, 4096)'
    )
    
    parser.add_argument(
        '--curve', '-c',
        choices=['P-256', 'P-384', 'P-521'],
        default='P-256',
        help='Кривая для ECDSA ключа (по умолчанию: P-256)'
    )
    
    parser.add_argument(
        '--private-key', '-p',
        help='Имя файла для приватного ключа'
    )
    
    parser.add_argument(
        '--public-key', '-u',
        help='Имя файла для публичного ключа'
    )
    
    parser.add_argument(
        '--passphrase',
        action='store_true',
        help='Запросить пароль для защиты приватного ключа'
    )
    
    parser.add_argument(
        '--comment',
        help='Комментарий для ключа'
    )
    
    args = parser.parse_args()
    
    # Валидация аргументов
    if args.type == 'rsa' and not args.size:
        args.size = 2048
    elif args.type != 'rsa' and args.size:
        print("⚠️  Размер ключа можно указать только для RSA ключей")
        sys.exit(1)
    
    # Запрос пароля если нужно
    passphrase = None
    if args.passphrase:
        passphrase = getpass.getpass("Введите пароль для приватного ключа: ")
        if passphrase:
            passphrase_confirm = getpass.getpass("Подтвердите пароль: ")
            if passphrase != passphrase_confirm:
                print("❌ Пароли не совпадают!")
                sys.exit(1)
    
    try:
        generator = SSHKeyGenerator()
        generator.generate_key_pair(
            key_type=args.type,
            key_size=args.size,
            curve_name=args.curve,
            private_key_file=args.private_key,
            public_key_file=args.public_key,
            passphrase=passphrase,
            comment=args.comment
        )
        
    except Exception as e:
        print(f"❌ Ошибка при генерации ключей: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
