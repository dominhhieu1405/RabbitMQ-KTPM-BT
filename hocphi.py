import json

import pika


EXCHANGE = "thong_bao_dang_ky"
QUEUE = "hoc_phi_queue"

# Don gia minh hoa: 500.000 dong / tin chi
DON_GIA_TIN_CHI = 500_000

# Luu ma thong bao da xu ly de tranh tinh tien trung
# Luu y: set nay ton tai trong luc chuong trinh dang chay.
processed_ids = set()

# Tong hoc phi da tinh theo tung sinh vien trong lan chay nay
tong_hoc_phi = {}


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

        notification_id = data["notification_id"]
        student_id = data["student_id"]
        course_code = data["course_code"]
        credits = int(data["credits"])

        print("\n========== HOC PHI ==========")

        if notification_id in processed_ids:
            print("Thong bao nay da duoc xu ly, khong tinh lai!")
        else:
            processed_ids.add(notification_id)

            hoc_phi_mon = credits * DON_GIA_TIN_CHI
            tong_hoc_phi[student_id] = (
                tong_hoc_phi.get(student_id, 0) + hoc_phi_mon
            )

            print(f"Ma sinh vien: {student_id}")
            print(f"Mon hoc: {course_code}")
            print(f"So tin chi: {credits}")
            print(f"Don gia: {DON_GIA_TIN_CHI:,} VND/tin chi")
            print(f"Hoc phi mon nay: {hoc_phi_mon:,} VND")
            print(f"Tong hoc phi cua SV: {tong_hoc_phi[student_id]:,} VND")

        print("=============================\n")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue=QUEUE,
        on_message_callback=receive_message,
        auto_ack=False
    )

    print("Hoc phi dang cho thong bao... Nhan Ctrl+C de dung.")
    channel.start_consuming()


if __name__ == "__main__":
    main()
