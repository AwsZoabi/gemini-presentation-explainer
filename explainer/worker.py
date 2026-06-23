import asyncio
import json
import traceback

from sqlalchemy import select

from db.database import Base, SessionLocal, engine
from db.models import Upload
from gemini_explainer import explain_presentation
from shared_paths import ensure_directories


SLEEP_SECONDS = 10


def save_output(upload: Upload, data):
    with open(upload.output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def get_pending_upload_ids():
    with SessionLocal() as session:
        result = session.execute(
            select(Upload.id)
            .where(Upload.status == "pending")
            .order_by(Upload.upload_time.asc())
        )

        return list(result.scalars())


async def process_upload(upload_id: int):
    with SessionLocal() as session:
        upload = session.get(Upload, upload_id)

        if upload is None:
            print(f"Upload id {upload_id} was not found.")
            return

        try:
            print(f"Starting upload: uid={upload.uid}, filename={upload.filename}")

            if not upload.upload_path.exists():
                upload.mark_failed("Uploaded file was not found on disk.")
                session.commit()
                print(f"Failed upload: uid={upload.uid}, file does not exist.")
                return

            upload.mark_processing()
            session.commit()

            results = await explain_presentation(upload.upload_path)

            save_output(upload, results)

            errors = []
            for result in results:
                if "error" in result:
                    errors.append(result["error"])

            if errors:
                upload.mark_failed(errors[0])
                session.commit()
                print(f"Failed upload: uid={upload.uid}, filename={upload.filename}")
                print(f"Error: {errors[0]}")
            else:
                upload.mark_done()
                session.commit()
                print(f"Finished upload: uid={upload.uid}, filename={upload.filename}")

        except Exception as error:
            error_text = str(error)
            full_error = traceback.format_exc()

            upload.mark_failed(error_text)
            session.commit()

            print(f"Failed upload: uid={upload.uid}, filename={upload.filename}")
            print(full_error)


async def run_worker():
    ensure_directories()
    Base.metadata.create_all(bind=engine)

    print("Explainer worker started.")

    while True:
        pending_ids = get_pending_upload_ids()

        if not pending_ids:
            print("No pending uploads.")

        for upload_id in pending_ids:
            await process_upload(upload_id)

        await asyncio.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    asyncio.run(run_worker())