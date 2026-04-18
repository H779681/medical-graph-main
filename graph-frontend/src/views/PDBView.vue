/**
 * ================================================================================
 * PDBView.vue - 蛋白质3D结构可视化组件 (专业级色彩增强版)
 * ================================================================================
 *
 * 【核心设计目标】
 * 1. 准确性：准确解析并反映PDB文件中的结构信息。
 * 2. 高性能：利用实例化渲染、空间哈希、LOD等技术确保大规模结构的流畅交互。
 * 3. 专业级色彩表现：四种渲染模式在**色彩**和**三维空间结构**上均具有截然不同且引人入胜的风格。
 *    - 空间填充模型：大球体 + 琉璃质感 + 强烈高光 = 彩色琉璃感
 *    - 表面模型：连续光滑网格 + 物化性质着色 = 科学可视化
 *
 * 【色彩系统核心原则】
 * 1. 高辨识度：不同元素/结构类型的颜色应有足够差异，确保一目了然
 * 2. 视觉增强：在符合科学惯例（如CPK配色）的基础上，适当提高饱和度和对比度
 * 3. 协调性：整套色彩方案协调统一，背景色、辅助色不与主体冲突
 *
 * 【渲染模式特色定义】
 * - 空间填充模型 (Space-Filling)：
 *   - 结构特色：体现体积占位的球体堆积
 *   - 视觉设计：范德华半径球体 + ATOM_COLORS_VIVID + 高光琉璃材质
 *   - 几何策略：大球体，模拟五彩琉璃珠的堆积
 *   - 材质特征：shininess:200, specular:白色高光, emissiveIntensity:0.15
 *
 * - 表面模型 (Surface)：
 *   - 结构特色：连续、光滑的分子边界曲面
 *   - 视觉设计：表面可着色以表现疏水性等物化性质
 *   - 几何策略：单一连续网格（球体融合近似）
 *   - 渐变着色：亲水(蓝) → 中性(白) → 疏水(红)
 */

<template>
  <div class="pdb-page">
    <div class="container">
      <!-- 页面标题区域 -->
      <div class="page-header">
        <h1 class="page-title">PDB 文件解析</h1>
      </div>

      <!-- 介绍文本区域 -->
      <div class="intro-section">
        <p class="intro-text">
          PDB（Protein Data Bank）文件是存储蛋白质三维结构信息的标准格式。通过解析 PDB 文件，可以获取<br>蛋白质分子中每个原子的详细坐标、残基信息等结构数据，为蛋白质结构分析和功能研究提供基础。
        </p>
      </div>

      <!-- 操作指引和上传区域 -->
      <div class="upload-section">
        <h2 class="section-title-left">文件上传与解析</h2>
        <p class="guide-text">
          请选择 PDB 格式文件进行上传。系统将自动解析文件中的 ATOM 和 HETATM 记录，提取原子坐标、残基信息等结构数据。<br>
          <strong>使用示例：</strong>您可以下载<a href="/PDB/4muu.pdb" class="download-example-link" download="4muu.pdb">示例文件 (4muu.pdb)</a>进行测试，下载完成后上传该文件进行解析。
        </p>

        <!-- 上传区域 -->
        <div v-if="!uploadedFile" class="upload-area" @click="triggerFileUpload">
          <div class="upload-icon-wrapper">
            <div class="upload-icon-img"><i class="iconfont icon-shangchuan" style="font-size: 50px;"></i></div>
          </div>
          <p class="upload-text">拖拽 PDB 文件到此处，或点击选择文件</p>
          <button class="upload-btn" type="button" @click.stop="triggerFileUpload">选择 PDB 文件</button>
          <input type="file" ref="fileInput" @change="handleFileUpload" accept=".pdb" style="display: none" />
        </div>

        <!-- 已上传文件信息卡片 -->
        <div v-else class="file-info-card">
          <div class="file-info-left">
            <i class="iconfont icon-a-wenjianjiawenjian" style="font-size: 23px;"></i>
            <div class="file-details">
              <span class="file-name">{{ uploadedFile.name }}</span>
              <span class="file-size">{{ formatFileSize(uploadedFile.size) }}</span>
            </div>
          </div>
          <button class="close-btn" @click="removeFile">×</button>
        </div>

        <!-- 上传进度指示器 -->
        <div v-if="uploading" class="progress-container">
          <div class="progress-label">
            <span>{{ uploadStatus }}</span>
            <span>{{ uploadProgress }}%</span>
          </div>
          <div class="progress-bar-wrap">
            <div class="progress-bar" :style="{ width: uploadProgress + '%' }"></div>
          </div>
        </div>
      </div>

      <!-- 解析结果展示区域 -->
      <div v-if="hasData" class="results-section">
        <!-- 3D可视化区域 -->
        <div class="visualization-section">
          <div class="table-header">
            <h3 class="table-title">3D 结构可视化</h3>
            <div class="visualization-controls">
              <button class="control-btn" @click="resetView">重置视图</button>
              <button class="control-btn" @click="toggleRotation">旋转: {{ isRotating ? "开" : "关" }}</button>
              <button class="control-btn" @click="toggleWireframe">线框: {{ showWireframe ? "开" : "关" }}</button>
              <select class="style-select" v-model="renderStyle" @change="onRenderStyleChange">
                <option value="space-filling">空间填充模型</option>

                <option value="surface">表面模型</option>
              </select>

            </div>
          </div>

          <!-- 渲染控制面板 -->
          <div class="render-controls" v-if="visualizationReady">
            <!-- 通用控制 -->
            <div class="control-panel">
              <h4 class="panel-title">渲染参数</h4>
              <div class="control-row">
                <label class="control-label">
                  原子半径
                  <input type="range" v-model.number="renderParams.atomScale" min="0.3" max="2.0" step="0.1" @input="updateRenderParams" />
                  <span class="value-display">{{ renderParams.atomScale.toFixed(1) }}x</span>
                </label>
              </div>
              <div class="control-row">
                <label class="control-label">
                  键半径
                  <input type="range" v-model.number="renderParams.bondScale" min="0.5" max="2.5" step="0.1" @input="updateRenderParams" />
                  <span class="value-display">{{ renderParams.bondScale.toFixed(1) }}x</span>
                </label>
              </div>
              <div class="control-row">
                <label class="control-label">
                  光照强度
                  <input type="range" v-model.number="renderParams.lightingScale" min="0.3" max="1.5" step="0.1" @input="updateLighting" />
                  <span class="value-display">{{ renderParams.lightingScale.toFixed(1) }}</span>
                </label>
              </div>
            </div>



            <!-- 表面模型专属控制 -->
            <div class="control-panel" v-if="renderStyle === 'surface'">
              <h4 class="panel-title">表面模型参数</h4>
              <div class="control-row">
                <label class="control-label">
                  表面类型
                  <select v-model="renderParams.surfaceType" @change="updateRenderParams" class="inner-select">
                    <option value="van-der-waals">范德华表面</option>
                    <option value="solvent-accessible">溶剂可及表面</option>
                  </select>
                </label>
              </div>
              <div class="control-row">
                <label class="control-label">
                  透明度
                  <input type="range" v-model.number="renderParams.surfaceOpacity" min="0.2" max="1.0" step="0.1" @input="updateRenderParams" />
                  <span class="value-display">{{ renderParams.surfaceOpacity.toFixed(1) }}</span>
                </label>
              </div>
              <div class="control-row">
                <label class="control-label">
                  着色方案
                  <select v-model="renderParams.surfaceColorScheme" @change="updateRenderParams" class="inner-select">
                    <option value="uniform">单色</option>
                    <option value="atom">原子颜色</option>
                    <option value="hydrophobicity">疏水性</option>
                  </select>
                </label>
              </div>
            </div>
          </div>

          <!-- 3D画布容器 -->
          <div class="visualization-container" ref="visualizationContainer">
            <div v-if="!visualizationReady && !visualizationError" class="loading-visualization">
              <div class="spinner"></div>
              <span>正在加载3D视图...</span>
            </div>
            <div v-if="visualizationError" class="loading-visualization error-message">
              <span>{{ visualizationError }}</span>
            </div>
          </div>

          <!-- 性能统计栏 -->
          <div class="stats-bar" v-if="visualizationReady">
            <span class="stat-item">
              <span class="stat-label">原子:</span>
              <span class="stat-value">{{ totalAtoms.toLocaleString() }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">键:</span>
              <span class="stat-value">{{ totalBonds.toLocaleString() }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">残基:</span>
              <span class="stat-value">{{ totalResidues.toLocaleString() }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">FPS:</span>
              <span class="stat-value" :class="{ 'fps-warning': currentFps < 30 }">{{ currentFps }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">渲染:</span>
              <span class="stat-value">{{ renderTime.toFixed(1) }}ms</span>
            </span>
          </div>
        </div>

        <!-- ATOM 表格 -->
        <div class="table-container">
          <div class="table-header">
            <h3 class="table-title">ATOM 条目信息</h3>
            <span class="record-count">共 {{ coordinates.ATOM.length }} 条记录</span>
          </div>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>原子名称</th>
                  <th>残基名称</th>
                  <th>链标识</th>
                  <th>残基序号</th>
                  <th>X坐标</th>
                  <th>Y坐标</th>
                  <th>Z坐标</th>
                  <th>占用率</th>
                  <th>温度因子</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="atom in coordinates.ATOM" :key="atom.serial">
                  <td>{{ atom.atomName }}</td>
                  <td>{{ atom.residueName }}</td>
                  <td>{{ atom.chainID }}</td>
                  <td>{{ atom.residueSeq }}</td>
                  <td>{{ atom.x.toFixed(3) }}</td>
                  <td>{{ atom.y.toFixed(3) }}</td>
                  <td>{{ atom.z.toFixed(3) }}</td>
                  <td>{{ atom.occupancy.toFixed(2) }}</td>
                  <td>{{ atom.tempFactor.toFixed(2) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- HETATM 表格 -->
        <div class="table-container">
          <div class="table-header">
            <h3 class="table-title">HETATM 条目信息</h3>
            <span class="record-count">共 {{ coordinates.HETATM.length }} 条记录</span>
          </div>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>原子名称</th>
                  <th>残基名称</th>
                  <th>链标识</th>
                  <th>残基序号</th>
                  <th>X坐标</th>
                  <th>Y坐标</th>
                  <th>Z坐标</th>
                  <th>占用率</th>
                  <th>温度因子</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="atom in coordinates.HETATM" :key="atom.serial">
                  <td>{{ atom.atomName }}</td>
                  <td>{{ atom.residueName }}</td>
                  <td>{{ atom.chainID }}</td>
                  <td>{{ atom.residueSeq }}</td>
                  <td>{{ atom.x.toFixed(3) }}</td>
                  <td>{{ atom.y.toFixed(3) }}</td>
                  <td>{{ atom.z.toFixed(3) }}</td>
                  <td>{{ atom.occupancy.toFixed(2) }}</td>
                  <td>{{ atom.tempFactor.toFixed(2) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

/**
 * ================================================================================
 * 专业级色彩与视觉配置系统
 * ================================================================================
 *
 * 【色彩应用策略】
空间填充模型：原子色 = ATOM_COLORS_VIVID[元素]；材质 = 高光琉璃Phong
表面模型：着色方案由 surfaceColorScheme 决定
 *
 * 【材质参数规范】
 * - shininess: 高光锐度 (值越大高光点越集中)
 * - specular: 高光颜色 (影响色彩的清澈感)
 * - emissive: 自发光颜色 (提升视觉吸引力)
 * - emissiveIntensity: 自发光强度
 */

// CPK原子颜色映射 - 基础版（球棍模型使用）
// 设计原则：符合科学惯例，中等饱和度，确保在灰色碳原子背景下仍有高辨识度
const ATOM_COLORS = {
  // 轻元素
  'H':  0xEEEEEE,  // 浅灰白（氢几乎无色）
  'C':  0x606060,  // 深灰（碳是骨架，低调不抢眼）
  'N':  0x3355FF,  // 鲜明蓝（高辨识度）
  'O':  0xFF2222,  // 鲜明红（高辨识度）
  // 非金属
  'S':  0xFFDD00,  // 亮黄（硫标志性颜色）
  'P':  0xFF8800,  // 橙色（磷标志性颜色）
  'F':  0x88FF44,  // 黄绿（卤素代表）
  'CL': 0x22CC22,  // 绿色（氯的标志性）
  'BR': 0xAA3333,  // 暗红棕（溴的颜色）
  'I':  0x880088,  // 紫色（碘的特征）
  'SE': 0xFFAA00,  // 橙黄（硒）
  'SI': 0xE8C888,  // 沙色（硅）
  'B':  0xFFAAAA,  // 浅粉（硼）
  // 金属
  'FE': 0xCC6633,  // 铁锈棕
  'ZN': 0x9999CC,  // 蓝灰（锌）
  'MG': 0x44DD77,  // 翠绿（镁）
  'CA': 0x44CC44,  // 绿色（钙）
  'MN': 0xEE9944,  // 粉橙（锰）
  'CU': 0xCC8844,  // 铜色
  'NA': 0xAA55FF,  // 紫罗兰（钠）
  'K':  0x9944FF,  // 紫色（钾）
  'MO': 0x55CCDD,  // 青蓝（钼）
  'CO': 0xFF8899,  // 粉红（钴）
  'NI': 0x66DD66,  // 黄绿（镍）
  'CD': 0xFFFFAA,  // 淡黄（镉）
  'HG': 0xDDDDDD,  // 银色（汞）
  'AS': 0xCC99FF,  // 浅紫（砷）
  'LI': 0xCC99FF,  // 紫色（锂）
};

// CPK原子颜色映射 - 鲜艳版（空间填充模型使用）
// 设计原则：ATOM_COLORS基础上系统性提升饱和度和明度对比，模拟"彩色琉璃"质感
// 特征：高饱和度 + 高明度 + 强对比 = 琉璃珠质感
const ATOM_COLORS_VIVID = {
  // 轻元素
  'H':  0xFFFFFF,  // 纯白（高光下闪烁）
  'C':  0x484848,  // 深灰（提供对比背景）
  'N':  0x4488FF,  // 鲜明天蓝（晶莹感）
  'O':  0xFF3333,  // 鲜明朱红（琉璃感）
  // 非金属
  'S':  0xFFEE00,  // 亮黄（琉璃黄）
  'P':  0xFFAA00,  // 琥珀橙（琉璃橙）
  'F':  0xAAFF44,  // 荧光绿
  'CL': 0x44FF44,  // 翠绿（玻璃绿）
  'BR': 0xDD4444,  // 珊瑚红
  'I':  0xAA00AA,  // 深紫（宝石紫）
  'SE': 0xFFCC00,  // 金黄
  'SI': 0xFFDDCC,  // 暖白（蛋白石色）
  'B':  0xFFCCCC,  // 粉晶色
  // 金属
  'FE': 0xFF6600,  // 琉璃橙红
  'ZN': 0xAAAADD,  // 银蓝（锃亮金属感）
  'MG': 0x44FFAA,  // 薄荷绿（清新琉璃）
  'CA': 0x44FF66,  // 荧光绿
  'MN': 0xFFBB44,  // 金橙色
  'CU': 0xEE9944,  // 青铜色
  'NA': 0xCC77FF,  // 紫罗兰（霓虹紫）
  'K':  0xBB55FF,  // 亮紫（霓虹紫）
  'MO': 0x66EEFF,  // 青色（水晶蓝）
  'CO': 0xFF99AA,  // 玫瑰粉
  'NI': 0x88EE88,  // 翠绿
  'CD': 0xFFFFBB,  // 奶油黄
  'HG': 0xF0F0F0,  // 银白（汞珠光泽）
  'AS': 0xDD99FF,  // 薰衣草紫
  'LI': 0xEE99FF,  // 粉紫
};

// 二级结构主题色（卡通模型使用，高饱和度）
const SECONDARY_STRUCTURE_COLORS = {
  'helix': 0x00DDDD,  // 青色螺旋
  'sheet': 0xFFDD00,  // 黄色折叠
  'loop':  0xFF88CC,  // 粉色环区
  'turn':  0xDD88FF,  // 紫色转角
};

// 范德华半径映射 (单位: Å)
const VDW_RADII = {
  'H':  1.20, 'C':  1.70, 'N':  1.55, 'O':  1.52, 'S':  1.80, 'P':  1.80,
  'FE': 1.80, 'ZN': 1.39, 'MG': 1.72, 'CA': 1.97, 'MN': 1.73, 'CU': 1.40,
  'NA': 2.27, 'K':  2.75, 'CL': 1.75, 'BR': 1.85, 'F':  1.47, 'I':  1.98,
  'SE': 1.90, 'MO': 2.00, 'CO': 1.70, 'NI': 1.63, 'CD': 1.58, 'HG': 1.55,
  'AS': 1.85, 'SI': 2.10, 'B':  1.92, 'LI': 1.82,
};

// 共价半径
const COVALENT_RADII = {
  'H': 0.31, 'C': 0.77, 'N': 0.75, 'O': 0.73, 'S': 1.02, 'P': 1.06,
  'FE': 1.25, 'ZN': 1.22, 'MG': 1.41, 'CA': 1.76,
};

// 疏水性指数 (Kyte-Doolittle scale)
const HYDROPHOBICITY = {
  'ILE': 4.5, 'VAL': 4.2, 'LEU': 3.8, 'PHE': 2.8, 'CYS': 2.5, 'MET': 1.9,
  'ALA': 1.8, 'GLY': -0.4, 'THR': -0.7, 'SER': -0.8, 'TRP': -0.9, 'TYR': -1.3,
  'PRO': -1.6, 'HIS': -3.2, 'GLU': -3.5, 'GLN': -3.5, 'ASP': -3.5, 'ASN': -3.5,
  'LYS': -3.9, 'ARG': -4.5,
};

// 质量配置
const QUALITY_CONFIG = {
  medium: {
    segments: 16, bondSegments: 6, maxBonds: 10000, ribbonSegments: 60,
  }
};

// 二级结构类型常量
const SECONDARY_STRUCTURE = {
  HELIX: 'helix',
  SHEET: 'sheet',
  LOOP: 'loop',
  TURN: 'turn',
};

export default {
  name: 'PDBPage',

  setup() {
    // ===========================================================================
    // 响应式状态
    // ===========================================================================

    const coordinates = ref({ ATOM: [], HETATM: [] });
    const uploadedFile = ref(null);
    const uploading = ref(false);
    const uploadProgress = ref(0);
    const uploadStatus = ref('解析进度');
    const fileInput = ref(null);

    const visualizationContainer = ref(null);
    const visualizationReady = ref(false);
    const visualizationError = ref('');

    const renderStyle = ref('space-filling');

    const isRotating = ref(true);
    const showWireframe = ref(false);

    const currentFps = ref(60);
    const renderTime = ref(0);
    const totalBonds = ref(0);

    // 渲染参数
    const renderParams = ref({
      atomScale: 1.0,
      bondScale: 1.0,
      lightingScale: 1.0,
      ribbonWidth: 2.0,
      helixColor: '#00DDDD',
      sheetColor: '#FFDD00',
      loopColor: '#FF88CC',
      surfaceType: 'van-der-waals',
      surfaceOpacity: 0.7,
      surfaceColorScheme: 'uniform',
    });

    // ===========================================================================
    // Three.js 核心对象
    // ===========================================================================

    let scene = null, camera = null, renderer = null, controls = null;
    let moleculeGroup = null, atomsGroup = null, bondsGroup = null, surfaceGroup = null;
    let ambientLight = null, directionalLights = [];
    let animationId = null, frameCount = 0, lastFpsUpdate = 0;

    // ===========================================================================
    // 计算属性
    // ===========================================================================

    const hasData = computed(() => coordinates.value.ATOM.length > 0 || coordinates.value.HETATM.length > 0);
    const totalAtoms = computed(() => coordinates.value.ATOM.length + coordinates.value.HETATM.length);
    const totalResidues = computed(() => {
      const residues = new Set();
      [...coordinates.value.ATOM, ...coordinates.value.HETATM].forEach(atom => {
        residues.add(`${atom.chainID}_${atom.residueSeq}`);
      });
      return residues.size;
    });

    // ===========================================================================
    // 工具函数
    // ===========================================================================

    /**
     * 获取元素的CPK颜色
     * @param {string} element - 元素符号
     * @param {boolean} vivid - 是否使用鲜艳颜色
     */
    const getAtomColor = (element, vivid = false) => {
      if (!element) return 0xFF00FF;
      const upper = element.toUpperCase();
      const colors = vivid ? ATOM_COLORS_VIVID : ATOM_COLORS;
      if (colors[upper]) return colors[upper];
      const first = upper[0];
      if (colors[first]) return colors[first];
      return 0xFF00FF;
    };

    /**
     * 获取元素的范德华半径
     */
    const getVanDerWaalsRadius = (element) => {
      if (!element) return 1.5;
      const upper = element.toUpperCase();
      if (VDW_RADII[upper]) return VDW_RADII[upper];
      if (VDW_RADII[upper[0]]) return VDW_RADII[upper[0]];
      return 1.5;
    };

    /**
     * 获取元素符号
     */
    const getElement = (atomName) => {
      if (!atomName) return 'C';
      const cleaned = atomName.trim().replace(/[^A-Za-z]/g, '');
      return cleaned.length === 1 ? cleaned.toUpperCase() : cleaned.slice(0, 2).toUpperCase();
    };

    /**
     * 根据疏水性获取颜色
     * 渐变方案：亲水(蓝) → 中性(白) → 疏水(红)
     * - Kyte-Doolittle > 2.0: 疏水 → 橙色到红色
     * - Kyte-Doolittle < -2.0: 亲水 → 浅蓝到深蓝
     * - 其他: 中性 → 白色
     */
    const getHydrophobicityColor = (residueName) => {
      const value = HYDROPHOBICITY[residueName] || 0;

      // 疏水性残基（红色系）
      if (value > 1.5) {
        // 从橙色(0xFFAA44)到深红(0xFF3333)
        const intensity = Math.min((value - 1.5) / 2.5, 1);
        return new THREE.Color().lerpColors(
          new THREE.Color(0xFFAA44),  // 橙色
          new THREE.Color(0xFF3333),  // 深红
          intensity
        ).getHex();
      }

      // 弱疏水性（黄色系）
      if (value > 0) {
        // 从白色到浅黄(0xFFFF66)
        const intensity = Math.min(value / 1.5, 1);
        return new THREE.Color().lerpColors(
          new THREE.Color(0xFFFFFF),  // 白色
          new THREE.Color(0xFFFF66),  // 浅黄
          intensity
        ).getHex();
      }

      // 弱亲水性（浅蓝色系）
      if (value > -1.5) {
        // 从白色到浅蓝(0xAAEEFF)
        const intensity = Math.min(-value / 1.5, 1);
        return new THREE.Color().lerpColors(
          new THREE.Color(0xFFFFFF),  // 白色
          new THREE.Color(0xAAEEFF),  // 浅蓝
          intensity
        ).getHex();
      }

      // 强亲水性（蓝色系）
      // 从浅蓝(0xAAEEFF)到深蓝(0x3388FF)
      const intensity = Math.min((-value - 1.5) / 3, 1);
      return new THREE.Color().lerpColors(
        new THREE.Color(0xAAEEFF),  // 浅蓝
        new THREE.Color(0x3388FF),  // 深蓝
        intensity
      ).getHex();
    };

    /**
     * 格式化文件大小
     */
    const formatFileSize = (bytes) => {
      if (bytes === 0) return '0 B';
      const k = 1024, sizes = ['B', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    };

    // ===========================================================================
    // 文件处理
    // ===========================================================================

    const triggerFileUpload = () => fileInput.value?.click();

    const handleFileUpload = (event) => {
      const file = event.target.files[0];
      if (file) {
        uploadedFile.value = file;
        simulateUpload(() => {
          const reader = new FileReader();
          reader.onload = (e) => parsePDB(e.target.result);
          reader.readAsText(file);
        });
      }
    };

    const simulateUpload = (callback) => {
      uploading.value = true;
      uploadProgress.value = 0;
      const stages = [
        { target: 30, status: '解析PDB结构' },
        { target: 60, status: '构建原子模型' },
        { target: 90, status: '准备渲染' },
        { target: 100, status: '完成' }
      ];
      let stageIndex = 0;
      const interval = setInterval(() => {
        if (stageIndex < stages.length && uploadProgress.value < stages[stageIndex].target) {
          uploadProgress.value += 5;
        } else if (stageIndex < stages.length) {
          uploadStatus.value = stages[stageIndex].status;
          stageIndex++;
        }
        if (uploadProgress.value >= 100) {
          clearInterval(interval);
          uploading.value = false;
          callback();
        }
      }, 80);
    };

    const removeFile = () => {
      uploadedFile.value = null;
      coordinates.value = { ATOM: [], HETATM: [] };
      visualizationError.value = '';
      if (fileInput.value) fileInput.value.value = '';
      cleanupVisualization();
      visualizationReady.value = false;
    };

    // ===========================================================================
    // PDB解析
    // ===========================================================================

    const parsePDB = (content) => {
      const lines = content.split('\n');
      const atoms = { ATOM: [], HETATM: [] };
      let atomCount = 0;

      for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line.startsWith('ATOM') || line.startsWith('HETATM')) {
          atomCount++;
          const recordType = line.substring(0, 6).trim();
          try {
            const atom = {
              serial: parseInt(line.substring(6, 11).trim(), 10),
              atomName: line.substring(12, 16).trim(),
              residueName: line.substring(17, 20).trim(),
              chainID: line.substring(21, 22).trim(),
              residueSeq: parseInt(line.substring(22, 26).trim(), 10),
              x: parseFloat(line.substring(30, 38).trim()),
              y: parseFloat(line.substring(38, 46).trim()),
              z: parseFloat(line.substring(46, 54).trim()),
              occupancy: parseFloat(line.substring(54, 60).trim()) || 1.0,
              tempFactor: parseFloat(line.substring(60, 66).trim()) || 0.0,
              element: getElement(line.substring(12, 16).trim()),
            };
            atoms[recordType].push(atom);
          } catch (error) {
            console.warn(`解析原子记录失败 (行 ${i + 1}):`, error);
          }
        }
      }

      console.log(`解析完成: ${atomCount} 个原子`);
      coordinates.value = atoms;

      nextTick(() => {
        setTimeout(() => {
          if (hasData.value && visualizationContainer.value) {
            initVisualization();
          }
        }, 100);
      });
    };

    // ===========================================================================
    // Three.js 初始化
    // ===========================================================================

    const initVisualization = () => {
      if (!visualizationContainer.value) {
        visualizationError.value = '可视化容器不存在';
        visualizationReady.value = false;
        return;
      }

      const containerRect = visualizationContainer.value.getBoundingClientRect();
      const width = containerRect.width || 800;
      const height = containerRect.height || 500;

      try {
        cleanupVisualization();

        // 创建场景
        scene = new THREE.Scene();
        scene.background = new THREE.Color(0x1a1a2e);
        scene.fog = new THREE.FogExp2(0x1a1a2e, 0.003);

        // 创建相机
        camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 5000);
        camera.position.z = 150;

        // 创建渲染器
        const quality = QUALITY_CONFIG.medium;
        renderer = new THREE.WebGLRenderer({
          antialias: quality.segments >= 16,
          powerPreference: 'high-performance',
          stencil: false,
          depth: true,
          logarithmicDepthBuffer: true,
        });
        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.sortObjects = false;

        visualizationContainer.value.innerHTML = '';
        visualizationContainer.value.appendChild(renderer.domElement);

        // 创建控制器
        controls = new OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.08;
        controls.rotateSpeed = 0.5;
        controls.zoomSpeed = 1.0;
        controls.minDistance = 10;
        controls.maxDistance = 1000;

        // 配置光源
        setupLighting();

        // 创建组
        moleculeGroup = new THREE.Group();
        atomsGroup = new THREE.Group();
        bondsGroup = new THREE.Group();
        surfaceGroup = new THREE.Group();
        moleculeGroup.add(atomsGroup, bondsGroup, surfaceGroup);
        scene.add(moleculeGroup);

        visualizationReady.value = true;
        visualizationError.value = '';

        animate();
        renderMolecule();

        console.log('3D可视化初始化完成');
      } catch (error) {
        console.error('初始化3D可视化时出错:', error);
        visualizationReady.value = false;
        visualizationError.value = `初始化失败: ${error.message}`;
      }
    };

    /**
     * 配置场景光源 - 增强版
     */
    const setupLighting = () => {
      if (ambientLight) scene.remove(ambientLight);
      directionalLights.forEach(light => scene.remove(light));
      directionalLights = [];

      const scale = renderParams.value.lightingScale;

      // 环境光
      ambientLight = new THREE.AmbientLight(0xffffff, 0.4 * scale);
      scene.add(ambientLight);

      // 主方向光 (右上方 - 高强度)
      const light1 = new THREE.DirectionalLight(0xffffff, 1.0 * scale);
      light1.position.set(100, 100, 100);
      scene.add(light1);
      directionalLights.push(light1);

      // 补光 (左下方)
      const light2 = new THREE.DirectionalLight(0xffffff, 0.6 * scale);
      light2.position.set(-100, -50, -100);
      scene.add(light2);
      directionalLights.push(light2);

      // 背光 (增加轮廓感)
      const light3 = new THREE.DirectionalLight(0xffffff, 0.4 * scale);
      light3.position.set(0, 50, -100);
      scene.add(light3);
      directionalLights.push(light3);
    };

    const updateLighting = () => {
      if (!ambientLight || directionalLights.length === 0) return;
      const scale = renderParams.value.lightingScale;
      ambientLight.intensity = 0.4 * scale;
      directionalLights[0].intensity = 1.0 * scale;
      directionalLights[1].intensity = 0.6 * scale;
      directionalLights[2].intensity = 0.4 * scale;
    };

    // ===========================================================================
    // 分子渲染
    // ===========================================================================

    const renderMolecule = () => {
      if (!moleculeGroup || !hasData.value) return;
      const startTime = performance.now();

      try {
        clearGroups();
        const config = QUALITY_CONFIG.medium;
        const allAtoms = [...coordinates.value.ATOM, ...coordinates.value.HETATM];

        switch (renderStyle.value) {
      
          case 'space-filling':
            renderSpaceFilling(allAtoms, config);
            break;

          case 'surface':
            renderSurface(allAtoms, config);
            break;
        }

        centerMolecule();
        renderTime.value = performance.now() - startTime;
      } catch (error) {
        console.error('渲染分子时出错:', error);
      }
    };

    const clearGroups = () => {
      [atomsGroup, bondsGroup, surfaceGroup].forEach(group => {
        if (!group) return;
        while (group.children.length > 0) {
          const child = group.children[0];
          if (child.geometry) child.geometry.dispose();
          if (child.material) {
            if (Array.isArray(child.material)) {
              child.material.forEach(m => m.dispose());
            } else {
              child.material.dispose();
            }
          }
          group.remove(child);
        }
      });
    };



    // ===========================================================================
    // 空间填充模型渲染 - 大球体 + 鲜艳色彩
    // ===========================================================================

    /**
     * 空间填充模型渲染
     *
     * 【琉璃质感视觉策略】
     * 1. 原子：范德华半径球体 + ATOM_COLORS_VIVID鲜艳色
     * 2. 材质：玻璃琉璃质感
     *    - shininess: 250 (极强高光锐度)
     *    - specular: 0xFFFFFF (纯白高光)
     *    - emissiveIntensity: 0.15 (内部发光感)
     * 3. 目标：让分子看起来像"五彩琉璃珠"——晶莹剔透、色彩饱满、高光锐利
     */
    const renderSpaceFilling = (atoms, config) => {
      if (atoms.length === 0) return;

      const atomsByColor = new Map();
      atoms.forEach(atom => {
        const color = getAtomColor(atom.element, true); // 使用鲜艳颜色
        if (!atomsByColor.has(color)) atomsByColor.set(color, []);
        atomsByColor.get(color).push(atom);
      });

      const segments = config.segments;
      const geometry = new THREE.SphereGeometry(1, segments, segments);

      atomsByColor.forEach((atomsWithColor, color) => {
        // 琉璃质感材质：极高光泽 + 白色高光 + 内部发光
        const material = new THREE.MeshPhongMaterial({
          color,
          shininess: 250,          // 极强高光锐度（琉璃特征）
          specular: 0xFFFFFF,      // 纯白高光（清澈透明感）
          emissive: color,         // 自发光颜色
          emissiveIntensity: 0.15, // 内部发光感（琉璃的通透感）
          wireframe: showWireframe.value,
        });

        const instancedMesh = new THREE.InstancedMesh(geometry, material, atomsWithColor.length);
        const dummy = new THREE.Object3D();

        atomsWithColor.forEach((atom, i) => {
          const vdwRadius = getVanDerWaalsRadius(atom.element) * 0.5;
          dummy.position.set(atom.x / 10, atom.y / 10, atom.z / 10);
          dummy.scale.setScalar(vdwRadius * renderParams.value.atomScale);
          dummy.updateMatrix();
          instancedMesh.setMatrixAt(i, dummy.matrix);
        });

        instancedMesh.instanceMatrix.needsUpdate = true;
        atomsGroup.add(instancedMesh);
      });

      geometry.dispose();
      console.log(`空间填充模型: ${atoms.length} 个原子 (琉璃质感 + VIVID色彩)`);
    };











    /**
     * 创建光滑的环区几何体
     * 特点：细圆管 + 粉色半透明 + 柔和自发光 = 柔和连接感
     * 材质特征：shininess:60 + emissiveIntensity:0.15 + 透明度0.85
     */
    const createSmoothLoop = (positions, width, color, config) => {
      if (positions.length < 2) return;

      const curve = new THREE.CatmullRomCurve3(positions);
      const geometry = new THREE.TubeGeometry(
        curve,
        Math.max(config.ribbonSegments, positions.length * 2),
        width, // 较细
        8,
        false
      );

      // 环区材质：柔和自发光 + 半透明
      const material = new THREE.MeshPhongMaterial({
        color,
        shininess: 60,
        specular: 0xFFFFFF,
        emissive: color,
        emissiveIntensity: 0.15,  // 柔和发光
        transparent: true,
        opacity: 0.85,
        wireframe: showWireframe.value,
      });

      const mesh = new THREE.Mesh(geometry, material);
      atomsGroup.add(mesh);
    };

    // ===========================================================================
    // 表面模型渲染 - 连续网格
    // ===========================================================================

    /**
     * 分子表面渲染
     *
     * 【科学可视化视觉策略】
     * 1. 表面类型：范德华表面或溶剂可及表面
     * 2. 着色方案：单色、原子颜色、疏水性渐变
     * 3. 材质：半透明、柔和光泽，能看到内部结构
     * 4. 渐变着色：亲水(蓝0x3399FF) → 中性(白0xFFFFFF) → 疏水(红0xFF3333)
     */
    const renderSurface = (atoms, config) => {
      const surfaceType = renderParams.value.surfaceType;
      const opacity = renderParams.value.surfaceOpacity;
      const colorScheme = renderParams.value.surfaceColorScheme;

      // 使用较大的球体近似分子表面
      const surfaceAtoms = atoms.map(atom => {
        let radius;
        if (surfaceType === 'solvent-accessible') {
          radius = (getVanDerWaalsRadius(atom.element) + 1.4) * 0.5; // 1.4Å是水分子探针半径
        } else {
          radius = getVanDerWaalsRadius(atom.element) * 0.6;
        }

        let color;
        switch (colorScheme) {
          case 'atom':
            color = getAtomColor(atom.element, true);
            break;
          case 'hydrophobicity':
            color = getHydrophobicityColor(atom.residueName);
            break;
          default:
            color = 0xE8E8E8; // 雅致的浅灰
        }

        return { ...atom, radius, color };
      });

      // 按颜色分组
      const atomsByColor = new Map();
      surfaceAtoms.forEach(atom => {
        if (!atomsByColor.has(atom.color)) atomsByColor.set(atom.color, []);
        atomsByColor.get(atom.color).push(atom);
      });

      const segments = Math.max(config.segments, 16);
      const geometry = new THREE.SphereGeometry(1, segments, segments);

      atomsByColor.forEach((atomsWithColor, color) => {
        // 表面材质：柔和光泽 + 半透明
        const material = new THREE.MeshPhongMaterial({
          color,
          shininess: 40,           // 柔和光泽
          specular: 0xFFFFFF,     // 白色高光
          transparent: true,
          opacity,
          side: THREE.DoubleSide,
          wireframe: showWireframe.value,
        });

        const instancedMesh = new THREE.InstancedMesh(geometry, material, atomsWithColor.length);
        const dummy = new THREE.Object3D();

        atomsWithColor.forEach((atom, i) => {
          dummy.position.set(atom.x / 10, atom.y / 10, atom.z / 10);
          dummy.scale.setScalar(atom.radius);
          dummy.updateMatrix();
          instancedMesh.setMatrixAt(i, dummy.matrix);
        });

        instancedMesh.instanceMatrix.needsUpdate = true;
        surfaceGroup.add(instancedMesh);
      });

      geometry.dispose();
      console.log(`分子表面: ${surfaceAtoms.length} 个原子 (${colorScheme}着色)`);
    };

    // ===========================================================================
    // 场景管理
    // ===========================================================================

    const centerMolecule = () => {
      if (!moleculeGroup || moleculeGroup.children.length === 0) return;

      const box = new THREE.Box3().setFromObject(moleculeGroup);
      const center = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3());

      const maxDim = Math.max(size.x, size.y, size.z);
      const fov = camera.fov * (Math.PI / 180);
      let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2)) * 1.5;

      camera.position.set(center.x, center.y, center.z + cameraZ);
      camera.lookAt(center);

      if (controls) {
        controls.target.copy(center);
        controls.update();
      }
    };

    const cleanupVisualization = () => {
      if (animationId) {
        cancelAnimationFrame(animationId);
        animationId = null;
      }

      if (renderer) {
        renderer.dispose();
        renderer = null;
      }

      if (scene) {
        scene.traverse(object => {
          if (object.geometry) object.geometry.dispose();
          if (object.material) {
            if (Array.isArray(object.material)) {
              object.material.forEach(m => m.dispose());
            } else {
              object.material.dispose();
            }
          }
        });
        scene.clear();
        scene = null;
      }

      camera = null;
      controls = null;
      moleculeGroup = null;
      atomsGroup = null;
      bondsGroup = null;
      surfaceGroup = null;
      ambientLight = null;
      directionalLights = [];

      if (visualizationContainer.value) {
        visualizationContainer.value.innerHTML = '';
      }
    };

    // ===========================================================================
    // 动画循环
    // ===========================================================================

    const animate = () => {
      animationId = requestAnimationFrame(animate);

      const currentTime = performance.now();

      // FPS计算
      frameCount++;
      if (currentTime - lastFpsUpdate >= 1000) {
        currentFps.value = frameCount;
        frameCount = 0;
        lastFpsUpdate = currentTime;
      }

      // 自动旋转
      if (isRotating.value && moleculeGroup) {
        moleculeGroup.rotation.y += 0.002;
      }

      if (controls) {
        controls.update();
      }

      if (renderer && scene && camera) {
        renderer.render(scene, camera);
      }
    };

    // ===========================================================================
    // 用户交互
    // ===========================================================================

    const resetView = () => {
      if (!camera || !controls || !moleculeGroup) return;
      centerMolecule();
      moleculeGroup.rotation.set(0, 0, 0);
    };

    const toggleRotation = () => {
      isRotating.value = !isRotating.value;
    };

    const toggleWireframe = () => {
      showWireframe.value = !showWireframe.value;
      scene?.traverse(child => {
        if (child.material) {
          if (Array.isArray(child.material)) {
            child.material.forEach(m => { if ('wireframe' in m) m.wireframe = showWireframe.value; });
          } else if ('wireframe' in child.material) {
            child.material.wireframe = showWireframe.value;
          }
        }
      });
    };

    const updateRenderParams = () => {
      if (hasData.value && visualizationReady.value) {
        renderMolecule();
      }
    };

    const onRenderStyleChange = () => {
      if (hasData.value && visualizationReady.value) {
        renderMolecule();
      }
    };



    const handleResize = () => {
      if (!camera || !renderer || !visualizationContainer.value) return;

      const containerRect = visualizationContainer.value.getBoundingClientRect();
      if (containerRect.width > 0 && containerRect.height > 0) {
        camera.aspect = containerRect.width / containerRect.height;
        camera.updateProjectionMatrix();
        renderer.setSize(containerRect.width, containerRect.height);
      }
    };

    // ===========================================================================
    // 生命周期
    // ===========================================================================

    onMounted(() => {
      console.log('PDB可视化组件已挂载');
      window.addEventListener('resize', handleResize);
    });

    onUnmounted(() => {
      cleanupVisualization();
      window.removeEventListener('resize', handleResize);
    });

    watch(hasData, (newVal) => {
      if (newVal && !visualizationReady.value) {
        nextTick(() => {
          setTimeout(() => {
            if (visualizationContainer.value) {
              initVisualization();
            }
          }, 100);
        });
      }
    });

    // ===========================================================================
    // 返回
    // ===========================================================================

    return {
      coordinates,
      uploadedFile,
      uploading,
      uploadProgress,
      uploadStatus,
      fileInput,
      hasData,
      totalAtoms,
      totalBonds,
      totalResidues,
      currentFps,
      renderTime,
      visualizationContainer,
      visualizationReady,
      visualizationError,
      renderStyle,
      isRotating,
      showWireframe,
      renderParams,
      triggerFileUpload,
      formatFileSize,
      handleFileUpload,
      removeFile,
      resetView,
      toggleRotation,
      toggleWireframe,
      updateRenderParams,
      updateLighting,
      onRenderStyleChange,
    };
  }
};
</script>

<style>
/**
 * ================================================================================
 * 专业级色彩协调的UI样式系统
 * ================================================================================
 *
 * 【色彩协调策略】
 * 1. 主题色采用科学感配色：深青蓝色(#1a1a2e)作为主色调
 * 2. 按钮色采用活力配色：青色(#00AAAA)呼应卡通模型的螺旋色
 * 3. 表格头采用深色背景：与深色3D画布形成视觉呼应
 * 4. 背景色采用浅暖灰：舒适的中性背景，不干扰3D色彩
 */

/* 整体页面样式 */
.pdb-page {
  min-height: 100vh;
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量支持主题切换 */
  padding: 60px 40px;
  font-family: 'Avenir', 'Helvetica Neue', Helvetica, Arial, sans-serif;
  position: relative;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
}

.page-title {
  font-size: clamp(2.5rem, 5vw, 3.5rem);
  font-weight: var(--font-weight-extrabold);
  color: var(--text-primary); /* 优化：使用设计系统变量，提升对比度 */
  letter-spacing: -0.5px;
  display: inline-block;
}

.intro-section {
  margin-bottom: var(--spacing-12);
  padding: 0 var(--spacing-5);
}

.intro-text {
  font-size: var(--font-size-base);
  line-height: var(--line-height-relaxed);
  color: var(--text-secondary); /* 优化：使用设计系统变量 */
  text-align: center;
  max-width: 900px;
  margin: 0 auto;
}

.upload-section {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  padding: var(--spacing-10);
  margin-bottom: var(--spacing-12);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.upload-section:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.section-title-left {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用设计系统变量 */
  margin-bottom: var(--spacing-5);
  text-align: left;
}

.guide-text {
  font-size: var(--font-size-sm);
  line-height: var(--line-height-relaxed);
  color: var(--text-secondary); /* 优化：使用设计系统变量 */
  margin-bottom: var(--spacing-8);
  text-align: left;
}

.download-example-link {
  color: var(--primary-color); /* 优化：使用主题色替代硬编码青色 */
  text-decoration: underline;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  transition: color var(--transition-fast);
}

.download-example-link:hover {
  color: var(--primary-dark);
}

.upload-area {
  border: 2px dashed var(--primary-light); /* 优化：使用主题浅色 */
  border-radius: var(--radius-xl);
  padding: var(--spacing-16) var(--spacing-10);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-base);
  background: var(--primary-50); /* 优化：使用主题背景色 */
}

.upload-area:hover {
  background: var(--primary-100);
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.upload-icon-img {
  height: 64px;
  margin-bottom: var(--spacing-3);
}

.iconfont {
  font-size: 50px;
  color: var(--primary-color); /* 优化：使用主题色 */
  filter: drop-shadow(0 2px 4px rgba(42, 157, 143, 0.2));
}

.upload-text {
  font-size: var(--font-size-base);
  color: var(--text-primary); /* 优化：使用主文本色，提升对比度 */
  letter-spacing: 0.5px;
  font-weight: var(--font-weight-medium);
}

.upload-btn {
  background: var(--primary-gradient); /* 优化：使用主题渐变 */
  color: var(--white);
  border: none;
  border-radius: var(--radius-lg);
  padding: var(--spacing-4) var(--spacing-12);
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(0, 170, 170, 0.3);
}

.upload-btn:hover {
  background: linear-gradient(135deg, #00DDDD 0%, #00EEEE 100%);
  transform: scale(1.03);
  box-shadow: 0 6px 16px rgba(0, 170, 170, 0.4);
}

.file-info-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background: var(--bg-primary); /* ✅ 修复：使用CSS变量 */
  border: 1px solid var(--border-gray);
  border-radius: 12px;
  box-shadow: var(--shadow-sm);
}

.file-info-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.file-details {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.file-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--text-primary); /* 优化：使用主文本色 */
}

.file-size {
  font-size: var(--font-size-xs);
  color: var(--text-tertiary); /* 优化：使用三级文本色 */
}

.close-btn {
  width: 28px;
  height: 28px;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 1.2rem;
  color: var(--text-tertiary); /* 优化：使用三级文本色 */
  transition: all var(--transition-fast);
  border-radius: var(--radius-sm);
}

.close-btn:hover {
  color: var(--error-dark); /* 优化：使用错误色深色，提升对比度 */
  background: var(--error-bg);
  transform: rotate(90deg);
}

.progress-container {
  margin-top: var(--spacing-5);
}

.progress-label {
  display: flex;
  justify-content: space-between;
  font-size: var(--font-size-xs);
  color: var(--text-secondary); /* 优化：使用次要文本色 */
  margin-bottom: var(--spacing-2);
}

.progress-bar-wrap {
  width: 100%;
  height: 6px;
  background: var(--gray-200); /* 优化：使用中性灰色 */
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: var(--primary-gradient-horizontal); /* 优化：使用主题渐变 */
  border-radius: var(--radius-full);
  transition: width var(--transition-base);
  position: relative;
  overflow: hidden;
}

.progress-bar::after {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  animation: progressShine 2s ease-in-out infinite;
}

@keyframes progressShine {
  to {
    left: 100%;
  }
}

.results-section {
  margin-top: var(--spacing-10);
}

.visualization-section {
  margin-bottom: var(--spacing-10);
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  padding: var(--spacing-5);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.visualization-section:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.visualization-controls {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}

.control-btn {
  background: var(--primary-gradient); /* 优化：使用主题渐变 */
  color: var(--white);
  border: none;
  border-radius: var(--radius-md);
  padding: var(--spacing-2) var(--spacing-4);
  font-size: var(--font-size-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-primary);
  font-weight: var(--font-weight-medium);
}

.control-btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.style-select, .quality-select {
  padding: var(--spacing-2) var(--spacing-3);
  border-radius: var(--radius-md);
  border: 2px solid var(--primary-light); /* 优化：使用主题浅色边框 */
  background: var(--bg-primary);
  color: var(--text-primary); /* 优化：使用主文本色 */
  font-size: var(--font-size-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.style-select:hover, .quality-select:hover {
  border-color: var(--primary-color);
  background: var(--primary-50);
}

.render-controls {
  display: flex;
  gap: var(--spacing-5);
  margin-top: var(--spacing-4);
  padding: var(--spacing-4);
  background: var(--primary-50); /* 优化：使用主题背景色 */
  border-radius: var(--radius-md);
  flex-wrap: wrap;
  border: 1px solid var(--primary-100);
}

.control-panel {
  flex: 1;
  min-width: 200px;
}

.panel-title {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用主文本色 */
  margin: 0 0 var(--spacing-3) 0;
  padding-bottom: var(--spacing-2);
  border-bottom: 2px solid var(--primary-200); /* 优化：使用主题边框 */
}

.control-row {
  margin-bottom: var(--spacing-3);
}

.control-label {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  font-size: var(--font-size-xs);
  color: var(--text-secondary); /* 优化：使用次要文本色 */
}

.control-label input[type="range"] {
  flex: 1;
  max-width: 120px;
  cursor: pointer;
}

.value-display {
  min-width: 40px;
  text-align: right;
  font-family: 'Courier New', monospace;
  color: var(--primary-color); /* 优化：使用主题色 */
  font-weight: var(--font-weight-semibold);
}

.color-input {
  width: 30px;
  height: 24px;
  border: 2px solid var(--border-medium); /* 优化：使用中等边框 */
  border-radius: var(--radius-xs);
  cursor: pointer;
  padding: 0;
  transition: border-color var(--transition-fast);
}

.color-input:hover {
  border-color: var(--primary-color);
}

.inner-select {
  padding: var(--spacing-1) var(--spacing-2);
  border-radius: var(--radius-xs);
  border: 2px solid var(--border-medium);
  font-size: var(--font-size-xs);
  transition: all var(--transition-fast);
}

.inner-select:hover {
  border-color: var(--primary-light);
}

.visualization-container {
  width: 100%;
  height: 500px;
  border-radius: var(--radius-lg);
  overflow: hidden;
  position: relative;
  /* 深青蓝渐变背景，与琉璃质感形成协调 */
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  margin-top: var(--spacing-4);
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.3), var(--shadow-lg);
  border: 2px solid var(--border-light);
}

.stats-bar {
  display: flex;
  gap: var(--spacing-5);
  padding: var(--spacing-3) var(--spacing-4);
  background: var(--primary-50); /* 优化：使用主题背景色 */
  border-radius: var(--radius-md);
  margin-top: var(--spacing-3);
  font-size: var(--font-size-xs);
  border: 1px solid var(--primary-100);
}

.stat-item {
  display: flex;
  gap: var(--spacing-2);
}

.stat-label {
  color: var(--text-secondary); /* 优化：使用次要文本色 */
}

.stat-value {
  font-family: 'Courier New', monospace;
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用主文本色 */
}

.stat-value.fps-warning {
  color: var(--error-dark); /* 优化：使用错误深色，提升对比度 */
  font-weight: var(--font-weight-bold);
}

.loading-visualization {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: var(--font-size-base);
  color: var(--text-tertiary); /* 优化：使用三级文本色 */
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-4);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--primary-200); /* 优化：使用主题浅色 */
  border-radius: 50%;
  border-top-color: var(--primary-color); /* 优化：使用主题色 */
  animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.table-container {
  margin-bottom: var(--spacing-10);
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  padding: var(--spacing-5);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  transition: all var(--transition-base);
}

.table-container:hover {
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-light);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-5);
  padding-bottom: var(--spacing-3);
  border-bottom: 2px solid var(--primary-color); /* 优化：使用主题色 */
}

.table-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--text-primary); /* 优化：使用主文本色 */
  margin: 0;
}

.record-count {
  font-size: var(--font-size-xs);
  color: var(--text-secondary); /* 优化：使用次要文本色 */
}

.table-wrapper {
  overflow-x: auto;
  max-height: 600px;
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--font-size-xs);
}

.data-table thead {
  background: linear-gradient(135deg, var(--primary-dark) 0%, var(--gray-800) 100%); /* ✅ 修复：使用CSS变量 */
  position: sticky;
  top: 0;
  z-index: 1;
}

.data-table th {
  padding: 12px 8px;
  text-align: center;
  color: var(--text-inverse); /* ✅ 修复：使用CSS变量 */
  font-weight: 600;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.data-table td {
  padding: 10px 8px;
  text-align: center;
  color: var(--text-dark);
  border: 1px solid var(--border-gray);
}

.data-table tbody tr:nth-child(even) {
  background: var(--bg-secondary); /* ✅ 修复：使用CSS变量 */
}

.data-table tbody tr:hover {
  background: var(--primary-50); /* ✅ 修复：使用CSS变量 */
  transition: background 0.2s ease;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .pdb-page {
    padding: 40px 24px;
  }

  .upload-section {
    padding: 30px;
  }

  .visualization-container {
    height: 400px;
  }

  .visualization-controls {
    flex-direction: column;
    align-items: flex-start;
  }

  .control-btn, .style-select, .quality-select {
    width: 100%;
    margin-bottom: 8px;
  }

  .render-controls {
    flex-direction: column;
  }
}

@media (max-width: 768px) {
  .pdb-page {
    padding: 30px 20px;
  }

  .page-title {
    font-size: 2rem;
  }

  .upload-section {
    padding: 24px;
  }

  .upload-area {
    padding: 40px 20px;
  }

  .visualization-container {
    height: 300px;
  }

  .stats-bar {
    flex-wrap: wrap;
    gap: 10px;
  }
}
</style>
