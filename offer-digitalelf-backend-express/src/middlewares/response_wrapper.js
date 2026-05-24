/**
 * @file Express 响应格式统一包装中间件
 * @description 拦截 res.json() 调用，自动将控制器返回的纯数据包装为 { code: 1, msg: '', data } 统一格式
 * @uses express - 中间件机制与响应拦截
 */

/**
 * 响应包装中间件
 * @description 重写 res.json 方法，对未包装的响应数据自动添加统一外层结构；
 *              如果数据已经包含 code 字段则原样返回，避免重复包装
 * @param {import('express').Request} req - 请求对象
 * @param {import('express').Response} res - 响应对象
 * @param {import('express').NextFunction} next - 下一个中间件
 */
export function responseWrapper(req, res, next) {
    const originalJson = res.json.bind(res);

    // 重写 json 方法以自动包装响应
    res.json = (data) => {
        // 如果数据为 null 或不含 code 字段，说明是业务数据，需要包装
        if (data === null || (data && typeof data === 'object' && !('code' in data))) {
            const response = {
                code: 1, // 1 表示成功
                msg: '',
                data: data
            };
            return originalJson(response);
        }
        // 已包含 code 字段（如错误处理已包装），原样返回
        return originalJson(data);
    };

    next();
}