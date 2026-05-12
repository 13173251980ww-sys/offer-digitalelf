import {createRouter, createWebHashHistory} from 'vue-router'

import StartPage from "@/views/start/StartPage.Vue";
import MainMenuPage from "@/views/main-menu/MainMenuPage.Vue"

const router = createRouter({
    /* createWebHistory()
    理念：URL 是真实路径，服务器要配合前端路由。

    createWebHashHistory()
    理念：URL 的 # 后面是前端私有状态，服务器不用管。
    由于我们使用Electron
    Electron 里通常没有传统 Web 服务器，尤其生产环境 loadFile() 是本地文件加载，所以 hash 模式更省心。*/

    history: createWebHashHistory(),

    routes: [
        {
            path: '',
            component: StartPage,
            meta: {
                name: 'start',
            }
        },
        {
            path: '/login',
            component: MainMenuPage,
            meta: {
                name: 'main-menu',
            }
        }
    ]
})
export default router