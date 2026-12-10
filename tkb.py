import json

import pika


EXCHANGE = "thong_bao_dang_ky"
QUEUE = "tkb_queue"

# Danh sach mon hoc cua tung sinh vien trong lan chay nay
danh_sach_mon = {}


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

        student_id = data["student_id"]
        course_code = data["course_code"]

        if student_id not in danh_sach_mon:
            danh_sach_mon[student_id] = []

        if course_code not in danh_sach_mon[student_id]:
            danh_sach_mon[student_id].append(course_code)

        print("\n====== THOI KHOA BIEU ======")
        print(f"Ma sinh vien: {student_id}")
        print("Danh sach mon hoc:")

        for index, course in enumerate(danh_sach_mon[student_id], start=1):
            print(f"{index}. {course}")

        print("============================\n")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue=QUEUE,
        on_message_callback=receive_message,
        auto_ack=False
    )

    print("Thoi khoa bieu dang cho thong bao... Nhan Ctrl+C de dung.")
    channel.start_consuming()


if __name__ == "__main__":
    main()
