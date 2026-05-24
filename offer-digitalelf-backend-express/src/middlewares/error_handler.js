/**
 * @file Express 全局错误处理中间件
 * @description 捕获路由处理中抛出的错误，统一返回 { code: 0, msg, data: null } 格式的错误响应
 * @uses express - 错误处理中间件机制
 */

/**
 * 全局错误处理中间件
 * @description Express 错误处理中间件（四个参数），捕获 next(err) 传递的错误并返回统一格式
 * @param {Error} err - 错误对象
 * @param {import('express').Request} req - 请求对象
 * @param {import('express').Response} res - 响应对象
 * @param {import('express').NextFunction} next - 下一个中间件
 */
export function errorHandler(err, req, res, next) {
    console.error(err);
    const status=err.status || 500;
    res.status(status).json({
        code: '0', // 0 表示业务异常
        msg: err.message || '服务器内部错误',
        data: null
    });
}