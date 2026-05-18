export const summariesRepository = {
    async getById(id = null) {
        if(id!=null){
            return{
                "code": "1",
                "msg": "",
                "data": [
                    {
                        "reply_score": 4,
                        "expression_score": 48,
                        "sum_score": 76
                    },
                    {
                        "reply_score": 95,
                        "expression_score": 21,
                        "sum_score": 22
                    }
                ]
            }
        }
    }
}