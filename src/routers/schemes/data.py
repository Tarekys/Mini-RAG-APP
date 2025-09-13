from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel):
    file_id : str = None # Optional
    chunk_size : Optional[int] = 100
    overlap : Optional[int] = 20
    do_reset: Optional[int] = 0    
    # هذا شكل البيانات التي ترسل لل api process endpoint

