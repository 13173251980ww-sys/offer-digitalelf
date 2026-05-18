export const summariesRepository = {
    async getById(id = null) {
        if(id!=null){
            return{
                "code": "1",
                "msg": "",
                "data": [
                    {
                        "id": 1,
                        "reply_score": 4,
                        "expression_score": 48,
                        "sum_score": 76
                    },
                ]
            }
        }
    }
}