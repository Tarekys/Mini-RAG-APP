"""
الملف دا يحتوي الرسائل الثابته التي تظهر للمستخدم عند اي عملية فقط
-> لما ننده ال response messages must => FILE_SIZE_EXCEEDED.value => عشان احصل على المحتوى الداخي
"""

from enum import Enum

class ResponseMessages(Enum):

    FILE_VALIDATED_SUCCESS = "file validated successfully"
    FILE_TYPE_NOT_ALLOWED = "Error: File type not allowed ❌"
    FILE_SIZE_EXCEEDED = "Error: File size exceeds the maximum limit ❌"
    FILE_UPLOADED_SUCCESSFULLY = "Message: File uploaded successfully✅"
    FILE_UPLOADED_FAILED = "Message: file upload failed"
    FILE_NOT_FOUND = "Error: File not found"

    SOURCE_NOT_FOUND = "Error: Source not found"

    FILE_PROCESSING_FAILED = "Error: File processing failed"
    FILE_PROCESSING_SUCCESS = "Message: File processed successfully✅"
 