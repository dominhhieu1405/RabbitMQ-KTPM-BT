import json
import uuid

import pika


EXCHANGE = "thong_bao_dang_ky"
QUEUES = ["email_queue", "hoc_phi_queue", "tkb_queue"]


def main():
    # Ket noi RabbitMQ tren cung VPS
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="127.0.0.1", port=5672)
    )
    channel = connection.channel()

    # Tao Fanout Exchange
    channel.exchange_declare(
        exchange=EXCHANGE,
        exchange_type="fanout",
        durable=True
    )

    # Tao san 3 Queue de thong bao khong bi mat khi consumer dang tat
    for queue_name in QUEUES:
        channel.queue_declare(queue=queue_name, durable=True)
        channel.queue_bind(exchange=EXCHANGE, queue=queue_name)

    last_notification = None

    print("=== CHUONG TRINH DANG KY MON ===")

    while True:
        print("\n1. Dang ky mon moi")
        print("2. Gui lai thong bao vua tao")
        print("0. Thoat")

        choice = input("Lua chon: ").strip()

        if choice == "1":
            student_id = input("Ma sinh vien: ").strip()
            course_code = input("Ma mon hoc: ").strip()

            try:
                credits = int(input("So tin chi: "))
                if credits <= 0:
                    print("So tin chi phai lon hon 0.")
                    continue
            except ValueError:
                print("So tin chi phai la mot so nguyen.")
                continue

            # Moi lan dang ky tao mot ma thong bao rieng
            last_notification = {
                "notification_id": str(uuid.uuid4()),
                "student_id": student_id,
                "course_code": course_code,
                "credits": credits
            }

            message = json.dumps(last_notification, ensure_ascii=False)

            channel.basic_publish(
                exchange=EXCHANGE,
                routing_key="",
                body=message,
                properties=pika.BasicProperties(
                    content_type="application/json",
                    delivery_mode=2,
                    message_id=last_notification["notification_id"]
                )
            )

            print("\nDa gui thong bao dang ky mon!")
            print("Ma thong bao:", last_notification["notification_id"])

        elif choice == "2":
            if last_notification is None:
                print("Chua co thong bao nao de gui lai.")
                continue

            # Gui lai dung thong bao cu, giu nguyen notification_id
            channel.basic_publish(
                exchange=EXCHANGE,
                routing_key="",
                body=json.dumps(last_notification, ensure_ascii=False),
                properties=pika.BasicProperties(
                    content_type="application/json",
                    delivery_mode=2,
                    message_id=last_notification["notification_id"]
                )
            )

            print("Da gui lai thong bao cu:")
            print("Ma thong bao:", last_notification["notification_id"])

        elif choice == "0":
            break

        else:
            print("Lua chon khong hop le.")

    connection.close()
    print("Da dong chuong trinh.")


if __name__ == "__main__":
    main()
