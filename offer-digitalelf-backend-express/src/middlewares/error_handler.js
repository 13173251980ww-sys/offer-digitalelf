export function errorHandler(err, req, res, next) {
    console.error(err);
    const status=err.status || 500;
    res.status(status).json({
        code: '0',
        msg: err.message || '服务器内部错误',
        data: null
    });
}