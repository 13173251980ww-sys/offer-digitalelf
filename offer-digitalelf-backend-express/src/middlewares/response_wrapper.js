export function responseWrapper(req, res, next) {
    const originalJson = res.json.bind(res);

    res.json = (data) => {
        if (data === null || (data && typeof data === 'object' && !('code' in data))) {
            const response = {
                code: '1',
                msg: '',
                data: data
            };
            return originalJson(response);
        }
        return originalJson(data);
    };

    next();
}