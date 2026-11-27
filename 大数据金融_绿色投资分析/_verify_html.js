// 用 Node 加载真实 ECharts，mock DOM，执行 HTML 内联脚本，验证三张图配置无运行时错误
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const DIR = process.argv[2];
const echarts = require(path.join(DIR, 'echarts.min.js'));

const store = {};
const document = {
  getElementById(id) {
    if (!store[id]) {
      store[id] = { id, textContent: '', addEventListener() {} };
    }
    return store[id];
  }
};
const window = { addEventListener() {} };

const calls = [];
echarts.init = function () {
  return { setOption(opt) { calls.push(opt); }, resize() {} };
};

const html = fs.readFileSync(path.join(DIR, '合并数据_三图汇总.html'), 'utf-8');
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const dataSrc = fs.readFileSync(path.join(DIR, 'chart_data.js'), 'utf-8');

const ctx = vm.createContext({ echarts, document, window, console });
vm.runInContext(dataSrc + '\nglobalThis.DATA = DATA;', ctx);
vm.runInContext(blocks[blocks.length - 1], ctx);

console.log('echarts version:', echarts.version || 'unknown');
console.log('setOption calls:', calls.length);
calls.forEach((o, i) => {
  console.log('  chart', i + 1, '| series:', o.series.length,
              '| x:', o.xAxis.type, '| y:', o.yAxis.type,
              '| toolbox:', !!o.toolbox);
});
console.log('rval text:', store['rval'] ? store['rval'].textContent : '(missing)');
if (calls.length !== 3) {
  console.error('EXPECTED 3 charts');
  process.exit(1);
}
console.log('HTML RUNTIME OK');
