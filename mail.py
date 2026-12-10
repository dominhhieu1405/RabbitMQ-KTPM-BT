import json

import pika


EXCHANGE = "thong_bao_dang_ky"
QUEUE = "email_queue"


def main():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="127.0.0.1", port=5672)
    )
    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="fanout",
        durable=True
    )
    channel.queue_declare(queue=QUEUE, durable=True)
    channel.queue_bind(exchange=EXCHANGE, queue=QUEUE)

    channel.basic_qos(prefetch_count=1)

    def receive_message(ch, method, properties, body):
        data = json.loads(body.decode("utf-8"))

        print("\n========== EMAIL ==========")
        print(f"Da gui email cho SV: {data['student_id']}")
        print(f"Mon hoc: {data['course_code']}")
        print(f"So tin chi: {data['credits']}")
        print(f"Ma thong bao: {data['notification_id']}")
        print("===========================\n")

        # Xac nhan da nhan va xu ly xong thong bao
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue=QUEUE,
        on_message_callback=receive_message,
        auto_ack=False
    )

    print("Email dang cho thong bao... Nhan Ctrl+C de dung.")
    channel.start_consuming()


if __name__ == "__main__":
    main()
