import json
import threading
import signal
import sys
from typing import Optional
import pika
from src.main_db import SQLiteDB
from src.main_embed_text import OllamaEmbed


class UpdateEmbedText(OllamaEmbed):
    def __init__(self):
        OllamaEmbed.__init__(self)
        self.db = SQLiteDB()
        self.running = True
        self.thread: Optional[threading.Thread] = None
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)

    def signal_handler(self, signum, frame):
        print("\n🛑 Получен сигнал остановки...")
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        sys.exit(0)

    def update(self) -> bool:
        try:
            self.thread = threading.Thread(target=self.consume_messages, daemon=False)
            self.thread.start()
            self.thread.join()
            return True
        except Exception as e:
            print(f"❌ Ошибка запуска потока: {e}")
            return False

    def consume_messages(self) -> None:
        self.db.remove_table()
        self.db.create_table()
        while self.running:
            connection = None
            try:
                connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host='localhost',
                        heartbeat=600,
                        blocked_connection_timeout=300
                    )
                )
                channel = connection.channel()
                channel.queue_declare(
                    queue='autoria',
                    durable=True,
                    arguments={'x-queue-type': 'quorum'}
                )

                def callback(ch, method, properties, body):
                    try:
                        body = body.decode("utf-8")
                        if body == "quite":
                            ch.basic_ack(delivery_tag=method.delivery_tag)
                            channel.stop_consuming()
                            connection.close()
                            self.running = False
                            return
                        msg = json.loads(body)
                        print(f"💾 Сохранено: {msg.get('title', 'No title')[:30]}...")
                        self.db.add_row(msg)
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                    except Exception as e:
                        print(f"❌ Ошибка обработки сообщения: {e}")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

                channel.basic_qos(prefetch_count=1)
                channel.basic_consume(queue='autoria', on_message_callback=callback, auto_ack=False)
                print(" [*] Ожидание сообщений... (нажмите Ctrl+C для выхода)")
                channel.start_consuming()

            except pika.exceptions.AMQPConnectionError as e:
                print(f"⚠️ Ошибка подключения: {e}")
                if self.running:
                    import time
                    time.sleep(5)  # Пауза перед переподключением
            except Exception as e:
                print(f"❌ Неожиданная ошибка: {e}")
            finally:
                if connection and connection.is_open:
                    connection.close()

        self.db.close()
        print("✅ Поток потребителя остановлен")
