document.addEventListener("DOMContentLoaded", () => {
  if (!window.Chart) return;
  Chart.defaults.color = "#8fa6bd";
  Chart.defaults.font.family = "DM Sans, sans-serif";
  const grid = "#26394e";
  const model = document.getElementById("modelChart");
  if (model) {
    const labels = JSON.parse(model.dataset.labels || "[]");
    const values = JSON.parse(model.dataset.values || "[]");
    new Chart(model, {type:"bar",data:{labels,datasets:[{label:"MAE",data:values,backgroundColor:["#28d6df","#548cff","#8b85ff"],borderRadius:8,maxBarThickness:48,borderSkipped:false}]},
      options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:"#071421",borderColor:"#2b5268",borderWidth:1,padding:12,displayColors:false}},scales:{x:{grid:{display:false},ticks:{color:"#9ab0c5"}},y:{beginAtZero:true,grid:{color:grid},ticks:{color:"#8299b0"}}}}});
  }
  const feature = document.getElementById("featureChart");
  if (feature) {
    const labels=JSON.parse(feature.dataset.labels||"[]"), values=JSON.parse(feature.dataset.values||"[]");
    new Chart(feature,{type:"bar",data:{labels,datasets:[{label:"Importance",data:values,backgroundColor:"#28cbd4",hoverBackgroundColor:"#67e4e9",borderRadius:6,maxBarThickness:16,borderSkipped:false}]},
      options:{indexAxis:"y",responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:"#071421",borderColor:"#2b5268",borderWidth:1}},scales:{x:{beginAtZero:true,grid:{color:grid},ticks:{color:"#8299b0"}},y:{grid:{display:false},ticks:{color:"#a9bed1"}}}}});
  }
});
