export const archivesRepository = {
    async getAll() {
        return{
            "code": "1",
            "msg": "",
            "data": {
                "namelist": [
                    {
                        "name": "面试记录一",
                        "id": 1
                    },
                    {
                        "name": "面试记录二",
                        "id": 2
                    }
                ]
            }
        }
    }
}