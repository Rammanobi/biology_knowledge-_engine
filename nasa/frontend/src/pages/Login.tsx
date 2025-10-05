import { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import './Login.css';
import { signInWithGoogle } from '../services/firebase';

export default function Login() {
  const navigate = useNavigate();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const rafRef = useRef<number | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext('2d')!;

    const resizeCanvas = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    class Star {
      x = Math.random() * canvas.width;
      y = Math.random() * canvas.height;
      pastY = this.y;
      size = Math.random() * 2 + 0.5;
      speed = Math.random() * 0.5 + 0.2;
      color: string;
      opacity = Math.random() * 0.5 + 0.5;
      constructor() {
        const colors = [
          'rgba(255, 255, 255,',
          'rgba(96, 213, 255,',
          'rgba(236, 72, 153,',
          'rgba(147, 51, 234,',
          'rgba(168, 239, 255,',
        ];
        this.color = colors[Math.floor(Math.random() * colors.length)];
      }
      reset() {
        this.x = Math.random() * canvas.width;
        this.y = 0;
        this.pastY = this.y;
        this.size = Math.random() * 2 + 0.5;
        this.speed = Math.random() * 0.5 + 0.2;
      }
      update() {
        this.pastY = this.y;
        this.y += this.speed;
        if (this.y > canvas.height) this.reset();
      }
      draw() {
        ctx.strokeStyle = this.color + this.opacity * 0.3 + ')';
        ctx.lineWidth = this.size / 2;
        ctx.beginPath();
        ctx.moveTo(this.x, this.pastY);
        ctx.lineTo(this.x, this.y);
        ctx.stroke();

        ctx.fillStyle = this.color + this.opacity + ')';
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fill();

        if (this.size > 1.5) {
          ctx.fillStyle = this.color + this.opacity * 0.3 + ')';
          ctx.beginPath();
          ctx.arc(this.x, this.y, this.size * 2, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    class ShootingStar {
      x = 0; y = 0; length = 0; speed = 0; size = 0; opacity = 1; angle = Math.PI / 4; active = false;
      constructor() { this.reset(); }
      reset() {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height / 2;
        this.length = Math.random() * 80 + 40;
        this.speed = Math.random() * 10 + 10;
        this.size = Math.random() * 2 + 1;
        this.opacity = 1; this.angle = Math.PI / 4; this.active = false;
      }
      activate() { this.reset(); this.active = true; }
      update() {
        if (!this.active) return;
        this.x += Math.cos(this.angle) * this.speed;
        this.y += Math.sin(this.angle) * this.speed;
        this.opacity -= 0.02;
        if (this.opacity <= 0 || this.x > canvas.width || this.y > canvas.height) this.reset();
      }
      draw() {
        if (!this.active) return;
        const gradient = ctx.createLinearGradient(
          this.x, this.y,
          this.x - Math.cos(this.angle) * this.length,
          this.y - Math.sin(this.angle) * this.length
        );
        gradient.addColorStop(0, `rgba(255, 255, 255, ${this.opacity})`);
        gradient.addColorStop(0.5, `rgba(96, 213, 255, ${this.opacity * 0.6})`);
        gradient.addColorStop(1, 'rgba(255, 255, 255, 0)');
        ctx.strokeStyle = gradient;
        ctx.lineWidth = this.size;
        ctx.beginPath();
        ctx.moveTo(this.x, this.y);
        ctx.lineTo(
          this.x - Math.cos(this.angle) * this.length,
          this.y - Math.sin(this.angle) * this.length
        );
        ctx.stroke();
      }
    }

    const stars = Array.from({ length: 200 }, () => new Star());
    const shootingStars = Array.from({ length: 3 }, () => new ShootingStar());
    const interval = window.setInterval(() => {
      if (Math.random() < 0.3) {
        const inactive = shootingStars.find(s => !s.active);
        if (inactive) inactive.activate();
      }
    }, 2000);

    const animate = () => {
      ctx.fillStyle = 'rgba(10, 14, 26, 0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      stars.forEach(s => { s.update(); s.draw(); });
      shootingStars.forEach(s => { s.update(); s.draw(); });
      rafRef.current = requestAnimationFrame(animate);
    };
    animate();

    return () => {
      window.removeEventListener('resize', resizeCanvas);
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      window.clearInterval(interval);
    };
  }, []);

  const onGoogle = async () => {
    try {
      await signInWithGoogle();
      navigate('/');
    } catch (e) {
      console.error(e);
      alert('Failed to sign in');
    }
  };

  const onGuest = () => navigate('/');

  return (
    <div>
      <canvas id="starfield" ref={canvasRef} />
      <div className="nebula" />
      <div className="container-login">
        <div className="card-login">
          <div className="brand-login">
            <img className="nasa-logo" src="https://upload.wikimedia.org/wikipedia/commons/e/e5/NASA_logo.svg" alt="NASA logo" />
            <div className="sbke-title">SBKE</div>
            <div className="sbke-subtitle">Space Biology Knowledge Engine</div>
          </div>

          <button className="google-btn" onClick={onGoogle}>
            <span className="g-badge">
              <svg className="google-icon" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
                <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
                <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05"/>
                <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
              </svg>
            </span>
            <span>Sign in with Google</span>
          </button>

          <a href="#" className="guest-link" onClick={(e) => { e.preventDefault(); onGuest(); }}>Continue as Guest</a>
        </div>
      </div>

      <div className="star-decoration" />
    </div>
  );
}
