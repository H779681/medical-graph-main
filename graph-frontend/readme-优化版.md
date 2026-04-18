# 医药知识图谱系统 - 前端优化版

## 项目简介

医药知识图谱系统是一个基于深度学习的生物医药大数据智能分析与预测平台，集成了实体识别、关系抽取、知识图谱可视化等功能，为医药研究提供全面的数据支持和智能分析。

## 优化亮点

### 1. 视觉设计升级

- **医疗主题特色**：采用医疗青(#2A9D8F)、生命绿(#81C784)、科技蓝(#4FC3F7)作为核心配色，增强医疗领域专业感
- **现代化界面**：优化了卡片设计、阴影效果和圆角处理，提升视觉层次感
- **响应式布局**：全面适配不同屏幕尺寸，确保在各种设备上的良好体验

### 2. 交互体验提升

- **流畅动画**：添加了页面切换、卡片悬停、按钮交互等微动效
- **主题切换**：优化了主题切换功能，支持浅色/深色/跟随系统三种模式
- **导航优化**：改进了导航菜单设计，增加了用户菜单和快捷操作

### 3. 功能增强

- **研究案例展示**：新增研究案例模块，展示系统在真实医药研究中的应用
- **数据可视化优化**：改进了图表样式和交互，提供更直观的数据展示
- **快速入口**：优化了快速入口设计，提升用户操作效率

## 文件结构

```
src/
├── assets/
│   ├── design-system-optimized.css  # 优化后的设计系统
│   └── ...
├── components/
│   ├── ThemeToggle-optimized.vue     # 优化后的主题切换组件
│   └── ...
├── views/
│   ├── HomeView-optimized.vue       # 优化后的首页
│   └── ...
├── App-optimized.vue                # 优化后的主应用组件
└── ...
```

## 使用方法

### 1. 替换原有文件

1. 备份原有的 `App.vue`、`HomeView.vue` 和 `ThemeToggle.vue` 文件
2. 将优化后的文件重命名为对应的文件名：
   - `App-optimized.vue` → `App.vue`
   - `HomeView-optimized.vue` → `HomeView.vue`
   - `ThemeToggle-optimized.vue` → `ThemeToggle.vue`
3. 将 `design-system-optimized.css` 重命名为 `design-system.css`，替换原有文件

### 2. 部署运行

```bash
# 安装依赖
npm install

# 开发环境运行
npm run dev

# 生产环境构建
npm run build
```

## 自定义配置

### 1. 主题色修改

在 `design-system.css` 文件中修改以下变量：

```css
/* 主色调系 - 医疗青蓝 */
--primary-hue: 174;
--primary-saturation: 56%;
--primary-lightness: 40%;

/* 辅助色系 - 生命翠绿 */
--accent-hue: 122;
--accent-saturation: 39%;
--accent-lightness: 64%;

/* 强调色系 - 科技蓝 */
--tech-hue: 197;
--tech-saturation: 100%;
--tech-lightness: 48%;
```

### 2. 添加新的研究案例

在 `HomeView.vue` 文件中的 `researchCases` 数组中添加新的案例：

```javascript
{
  category: '分类名称',
  title: '案例标题',
  description: '案例描述',
  image: '/public/research/image.jpg',
  link: '/research/path'
}
```

### 3. 自定义动画效果

在 `design-system.css` 文件中修改动画相关变量：

```css
/* 过渡动画 */
--transition-fastest: 100ms ease;
--transition-fast: 150ms ease;
--transition-base: 250ms ease;
--transition-slow: 350ms ease;
--transition-slower: 500ms ease;
```

## 浏览器兼容性

- Chrome 60+
- Firefox 60+
- Safari 12+
- Edge 79+

## 性能优化

- 使用CSS变量减少样式重复
- 优化动画性能，支持减少动画偏好
- 图片懒加载，提高页面加载速度
- 代码分割，按需加载组件

## 贡献指南

欢迎提交问题报告和功能建议。如需贡献代码，请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证

本项目基于 MIT 许可证开源 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系我们

如有问题或建议，请通过以下方式联系我们：

- 邮箱：contact@medical-graph.com
- 官网：www.medical-graph.com
- 电话：+86 123 4567 8900
