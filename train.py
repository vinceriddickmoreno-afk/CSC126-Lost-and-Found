from ultralytics import YOLO

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper


def main():
    model = YOLO("yolov8n.pt")
    model.train(
        data="/content/wallet-keys-glasses-detection-1/data.yaml",
        epochs=50,
        imgsz=640,
        batch=16,
        name="lost_and_found_final",
        patience=10,
        device=0,
    )


if __name__ == "__main__":
    main()
