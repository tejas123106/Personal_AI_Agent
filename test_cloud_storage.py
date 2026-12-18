
from secrets import randbelow

from backend.services.cloud_storage_service import (
    upload_document,
    download_document,
    delete_document,
    list_user_documents,
    validate_document
)


def main():

    print("Testing Supabase cloud storage...\n")

    user_a = 10**15 + randbelow(10**14)
    user_b = user_a + 1

    content = (
        b"Personal AI Agent cloud storage test."
    )

    storage_path = None

    try:

        result = upload_document(
            user_id=user_a,
            filename="test_document.txt",
            content=content
        )

        storage_path = result["storage_path"]

        assert result["status"] == "uploaded"

        print("Document upload: PASSED")

        downloaded = download_document(
            user_a,
            storage_path
        )

        assert downloaded == content

        print("Document download: PASSED")

        files = list_user_documents(user_a)

        assert any(
            item["name"] == storage_path.split("/")[-1]
            for item in files
        )

        print("Document listing: PASSED")

        try:

            download_document(
                user_b,
                storage_path
            )

        except PermissionError:

            print("Cross-user download blocked: PASSED")

        else:

            raise AssertionError(
                "User isolation failed."
            )

        try:

            delete_document(
                user_b,
                storage_path
            )

        except PermissionError:

            print("Cross-user deletion blocked: PASSED")

        else:

            raise AssertionError(
                "User isolation failed."
            )

        try:

            validate_document(
                "test.exe",
                b"test"
            )

        except ValueError:

            print("File type validation: PASSED")

        else:

            raise AssertionError(
                "Invalid file type accepted."
            )

        delete_document(
            user_a,
            storage_path
        )

        files = list_user_documents(user_a)

        assert not any(
            item["name"] == storage_path.split("/")[-1]
            for item in files
        )

        storage_path = None

        print("Document deletion: PASSED")

        print("\nAll cloud storage tests passed!")

    finally:

        if storage_path:

            delete_document(
                user_a,
                storage_path
            )


if __name__ == "__main__":

    main()
