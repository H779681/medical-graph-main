import { createRouter, createWebHistory } from 'vue-router'
import { beforeEachGuard, afterEachGuard, onErrorHandler } from './guards'
import LogView from "../views/user/LogView.vue";
import RegisterView from "../views/user/RegisterView.vue";
import BasicLayout from "../layouts/BasicLayout.vue";
import {useAuthStore} from "../stores/authStore.js";
import AdminLoginView from "../views/admin/AdminLoginView.vue";
import AdminLayout from "../layouts/AdminLayout.vue";
import {message} from "ant-design-vue";


const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [{
        path: '/',
        name: 'home',
        component: () => import('../views/HomeView.vue'),
        meta: {
            title: '首页',
            requiresAuth: false
        }
    },
        {
            path: '/login',
            name: 'login',
            component: LogView
        },
        {
            path: '/register',
            name: 'register',
            component: RegisterView
        },
        {
            path: '/admin/login',
            name: 'adminLogin',
            component: AdminLoginView
        },
        {
            path: '/admin',
            name: 'admin',
            component: AdminLayout,
            meta: {
                requiresAuth: true,
                requiresAdmin: true,
            }
        },
        {
            path: '/entity',
            name: 'entity',
            component: () => import('../views/EntityView.vue'),
            meta: {
                title: '实体识别',
                requiresAuth: false
            }
        },
        {
            path: '/relation',
            name: 'relation',
            component: () => import('../views/RelationView.vue'),
            meta: {
                title: '关系抽取',
                requiresAuth: false
            }
        },
        {
            path: '/knowledge',
            name: 'knowledge',
            component: () => import('../views/KnowledgeView.vue'),
            meta: {
                title: '知识更新',
                requiresAuth: false
            }
        },
        {
            path: '/graph',
            name: 'graph',
            component: () => import('../views/GraphView.vue'),
            meta: {
                title: '知识图谱',
                requiresAuth: false
            }
        },
        {
            path: '/pdb',
            name: 'pdb',
            component: () => import('../views/PDBView.vue'),
            meta: {
                title: 'PDB解析',
                requiresAuth: false
            }
        },
        {
            path: '/drug-query',
            name: 'drug-query',
            component: () => import('../views/drugqueryview.vue'),
            meta: {
                title: '药物信息查询',
                requiresAuth: false
            }
        },
        {
            path: '/drug-interaction',
            name: 'drug-interaction',
            component: () => import('../views/DrugInteractionView.vue'),
            meta: {
                title: '药物相互作用预测',
                requiresAuth: false
            }
        },
        {
            path: '/gene-expression',
            name: 'gene-expression',
            component: () => import('../views/GeneExpressionView.vue'),
            meta: {
                title: '基因表达量分析',
                requiresAuth: false
            }
        },
        {
            path: '/bio-graph',
            name: 'bio-graph',
            component: () => import('../views/BioMedicalGraphView.vue'),
            meta: {
                title: '生物医学图谱',
                requiresAuth: false
            }
        },
        // 知识图谱管理路由
        {
            path: '/knowledge/ner',
            name: 'knowledge-ner',
            component: () => import('../views/knowledge/NERView.vue'),
            meta: {
                title: '实体识别 - 知识图谱管理',
                requiresAuth: false
            }
        },
        {
            path: '/knowledge/relation-extraction',
            name: 'knowledge-relation-extraction',
            component: () => import('../views/knowledge/RelationExtractionView.vue'),
            meta: {
                title: '关系抽取 - 知识图谱管理',
                requiresAuth: false
            }
        },
        {
            path: '/knowledge/update',
            name: 'knowledge-update',
            component: () => import('../views/knowledge/KnowledgeUpdateView.vue'),
            meta: {
                title: '知识更新 - 知识图谱管理',
                requiresAuth: false
            }
        },
        {
            path: '/contact',
            name: 'contact',
            component: () => import('../views/ContactView.vue'),
            meta: {
                title: '联系我们',
                requiresAuth: false
            }
        },
        {
            path: '/about',
            name: 'about',
            component: () => import('../views/AboutView.vue'),
            meta: {
                title: '关于我们',
                requiresAuth: false
            }
        },
        {
            path: '/:pathMatch(.*)*',
            name: 'not-found',
            component: () => import('../views/NotFoundView.vue'),
            meta: {
                title: '页面未找到',
                requiresAuth: false
            }
        }
    ]
})

router.beforeEach((to, from, next) => {
    const authStore = useAuthStore()
    const user = authStore.user;
    if (to.meta.requiresAdmin && user?.role !== 'admin') {
        message.error('不是管理员');

        next('/admin/login')
    }
    else if (to.meta.requiresAuth && !user) {
        next('/login')
    } else {
        next()
    }
})

// 注册路由守卫
router.beforeEach(beforeEachGuard)
router.afterEach(afterEachGuard)
router.onError(onErrorHandler)

export default router
