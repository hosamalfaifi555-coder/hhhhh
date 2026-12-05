<script type="text/babel">
const { useState, useEffect, useRef } = React;

function DefenseSimulator() {
  const [simulationState, setSimulationState] = useState('IDLE'); // IDLE, LAUNCHED, DISCRIMINATING, DEFLECTED
  const [targets, setTargets] = useState([]);
  const [logs, setLogs] = useState([]);
  const canvasRef = useRef(null);

  const addLog = (msg) => {
    setLogs(prev => [{ time: new Date().toLocaleTimeString(), text: msg }, ...prev.slice(0, 5)]);
  };

  const startSimulation = () => {
    setSimulationState('LAUNCHED');
    addLog("تم رصد إطلاق صاروخ باليستي ونشر الأهداف الخداعية في الفضاء الخارجي.");
    
    // إنشاء هدف حقيقي وثلاثة بالونات خداعية
    const newTargets = [
      { id: 1, type: 'DECOY', x: 50, y: 50, vx: 2, vy: 1, radius: 6, color: '#00f2fe', active: true },
      { id: 2, type: 'DECOY', x: 80, y: 40, vx: 2, vy: 1, radius: 6, color: '#00f2fe', active: true },
      { id: 3, type: 'WARHEAD', x: 100, y: 60, vx: 2.2, vy: 1, radius: 9, color: '#ff4b1f', active: true, locked: false },
      { id: 4, type: 'DECOY', x: 130, y: 50, vx: 2, vy: 1, radius: 6, color: '#00f2fe', active: true }
    ];
    setTargets(newTargets);

    // الانتقال لمرحلة الغلاف الجوي والتمييز بعد 3 ثوانٍ
    setTimeout(() => {
      setSimulationState('DISCRIMINATING');
      addLog("الأجسام وصلت إلى طبقة الغلاف الجوي (100 كم). تفعيل خوارزمية التباطؤ (Atmospheric Drag)...");
    }, 3000);

    // التحييد بالليزر بعد 6 ثوانٍ
    setTimeout(() => {
      setSimulationState('DEFLECTED');
      addLog("تم التعرف على الرأس الحربي الحقيقي وتثبيت التوجيه الحراري. إطلاق نبضة الليزر لتحويل المسار!");
    }, 6500);
  };

  const resetSimulation = () => {
    setSimulationState('IDLE');
    setTargets([]);
    addLog("تمت إعادة ضبط النظام وجاهز للإطلاق.");
  };

  // حلقة الرسم والتحديث على الكانفاس
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let animationFrameId;

    let progress = 0;

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // رسم خلفية رادار / فضاء
      ctx.fillStyle = '#0b0f19';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // خط الغلاف الجوي
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.15)';
      ctx.setLineDash([5, 5]);
      ctx.beginPath();
      ctx.moveTo(canvas.width * 0.6, 0);
      ctx.lineTo(canvas.width * 0.6, canvas.height);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
      ctx.font = '12px sans-serif';
      ctx.fillText('خط الغلاف الجوي (Re-entry Line)', canvas.width * 0.6 + 10, 25);

      if (simulationState !== 'IDLE') {
        progress += 0.015;
        
        ctx.fillStyle = '#4ade80';
        ctx.fillText('منظومة الدفاع النشطة (SDS)', 20, 30);

        targets.forEach((t, index) => {
          // حساب الموقع الحركي
          let currentX = t.x + progress * 80 * t.vx;
          let currentY = t.y + progress * 40 * t.vy;

          // تأثير الغلاف الجوي (التباطؤ للبالونات والحفاظ على الزخم للرأس الحربي)
          if (currentX > canvas.width * 0.6) {
            if (t.type === 'DECOY') {
              // البالون يتباطأ وينحرف أسرع
              currentX -= (currentX - canvas.width * 0.6) * 0.25;
              currentY += Math.sin(progress * 10 + index) * 3; // ترنح
            } else {
              // الرأس الحقيقي يثبت ويستمر بكتلته
              if (simulationState === 'DEFLECTED' && currentX > canvas.width * 0.75) {
                // انحراف المسار بفعل الليزر
                currentY -= 1.8; 
              }
            }
          }

          // رسم الأجسام
          ctx.beginPath();
          ctx.arc(currentX, currentY, t.radius, 0, Math.PI * 2);
          ctx.fillStyle = t.color;
          ctx.fill();

          // تسميات وتتبع
          ctx.font = '10px sans-serif';
          if (t.type === 'WARHEAD') {
            ctx.fillStyle = '#ff4b1f';
            ctx.fillText('رأس حقيقي (Warhead)', currentX + 12, currentY - 5);
            
            // رسم دائرة القفل والليزر في مرحلة التحييد
            if (simulationState === 'DISCRIMINATING' || simulationState === 'DEFLECTED') {
              ctx.strokeStyle = '#22c55e';
              ctx.lineWidth = 2;
              ctx.beginPath();
              ctx.arc(currentX, currentY, 18 + Math.sin(Date.now() * 0.01) * 3, 0, Math.PI * 2);
              ctx.stroke();

              // رسم شعاع الليزر من المحطة
              if (simulationState === 'DEFLECTED') {
                ctx.strokeStyle = '#10b981';
                ctx.lineWidth = 3;
                ctx.beginPath();
                ctx.moveTo(50, canvas.height - 50);
                ctx.lineTo(currentX, currentY);
                ctx.stroke();
              }
            }
          } else {
            ctx.fillStyle = '#00f2fe';
            if (currentX > canvas.width * 0.6) {
              ctx.fillText('هدف خداعي (Decoy - تباطأ)', currentX + 10, currentY - 5);
            } else {
              ctx.fillText('خدعة', currentX + 10, currentY - 5);
            }
          }
        });
      }

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    return () => {
      cancelAnimationFrame(animationFrameId);
    };
  }, [simulationState, targets]);

  return (
    <div className="p-4 bg-slate-950 text-slate-100 rounded-xl shadow-2xl border border-slate-800 max-w-4xl mx-auto font-sans">
      <div className="flex justify-between items-center mb-4 border-b border-slate-800 pb-3">
        <div>
          <h2 className="text-xl font-bold text-cyan-400">🛡️ منظومة الدفاع الذكي (SDS) - محاكاة تفاعلية</h2>
          <p className="text-xs text-slate-400">نظام دمج المستشعرات وفرز الأهداف وتحييدها بالليزر</p>
        </div>
        <div className="flex gap-2">
          {simulationState === 'IDLE' ? (
            <button 
              onClick={startSimulation}
              className="px-4 py-2 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white rounded-lg font-medium text-sm transition shadow-lg shadow-cyan-900/40 cursor-pointer">
              إطلاق المحاكاة 🚀
            </button>
          ) : (
            <button 
              onClick={resetSimulation}
              className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg font-medium text-sm transition cursor-pointer">
              إعادة الضبط 🔄
            </button>
          )}
        </div>
      </div>

      <div className="relative rounded-lg overflow-hidden border border-slate-800 bg-slate-900">
        <canvas 
          ref={canvasRef} 
          width={800} 
          height={320} 
          className="w-full h-auto block"
        />
        <div className="absolute bottom-2 left-2 bg-slate-950/80 backdrop-blur px-3 py-1
