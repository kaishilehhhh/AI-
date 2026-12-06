from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder


def success_response(message:str="success",data=None):
    content={
            "code": 200,
            "message": message,
            "data":data
    }
#我们这个封装一个返回成功的方法，要适应所有fastapi格式的返回结果,所以要用jsonable_encoder()方法转换成json格式
    return JSONResponse(content=jsonable_encoder(content))