import json
import pika

EXCHANGE = "thong_bao_dang_ky"
QUEUE = "thong_ke_queue"

# Luu danh sach sinh vien theo tung mon
students = {}


def main():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="127.0.0.1", port=5672)
    )
    channel = connection.channel()

    # Ket noi vao Exchange hien tai
    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="fanout",
        durable=True
    )

    # Tao Queue rieng cho chuong trinh thong ke
    channel.queue_declare(queue=QUEUE, durable=True)

    channel.queue_bind(
        exchange=EXCHANGE,
        queue=QUEUE
    )

    channel.basic_qos(prefetch_count=1)

    def receive_message(ch, method, properties, body):
        data = json.loads(body.decode("utf-8"))

        student_id = data["student_id"]
        course_code = data["course_code"]

        if course_code not in students:
            students[course_code] = set()

        students[course_code].add(student_id)

        print("\n====== THONG KE SI SO ======")

        for course, student_list in students.items():
            print(f"Mon {course}: {len(student_list)} sinh vien")

        print("============================\n")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue=QUEUE,
        on_message_callback=receive_message,
        auto_ack=False
    )

    print("Thong ke dang cho thong bao... Nhan Ctrl+C de dung.")
    channel.start_consuming()


if __name__ == "__main__":
    main()
