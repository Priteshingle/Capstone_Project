from langchain_community.document_loaders import UnstructuredExcelLoader


def load_excel(file_path: str):

    loader = UnstructuredExcelLoader(
        file_path,
        mode="elements"
    )

    documents = loader.load()

    return documents