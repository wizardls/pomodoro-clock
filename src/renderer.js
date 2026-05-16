const { ipcRenderer } = require('electron');

class PomodoroTimer {
  constructor() {
    this.timeLeft = 25 * 60;
    this.totalTime = 25 * 60;
    this.isRunning = false;
    this.timer = null;
    this.currentMode = 'work';
    this.completedSessions = 0;
    this.totalFocusMinutes = 0;

    this.elements = {
      minutes: document.querySelector('.minutes'),
      seconds: document.querySelector('.seconds'),
      startBtn: document.getElementById('start-btn'),
      pauseBtn: document.getElementById('pause-btn'),
      resetBtn: document.getElementById('reset-btn'),
      modeBtns: document.querySelectorAll('.mode-btn'),
      progressCircle: document.querySelector('.progress-ring__circle-progress'),
      statusText: document.getElementById('status-text'),
      completedCount: document.getElementById('completed-count'),
      focusMinutes: document.getElementById('focus-minutes'),
      taskInput: document.getElementById('task-input'),
      notificationSound: document.getElementById('notification-sound')
    };

    this.circumference = 2 * Math.PI * 90;
    this.elements.progressCircle.style.strokeDasharray = `${this.circumference} ${this.circumference}`;
    this.elements.progressCircle.style.strokeDashoffset = 0;

    this.init();
  }

  init() {
    this.elements.startBtn.addEventListener('click', () => this.start());
    this.elements.pauseBtn.addEventListener('click', () => this.pause());
    this.elements.resetBtn.addEventListener('click', () => this.reset());

    this.elements.modeBtns.forEach(btn => {
      btn.addEventListener('click', (e) => this.switchMode(e.target));
    });

    this.loadStats();
    this.updateDisplay();
  }

  start() {
    if (!this.isRunning) {
      this.isRunning = true;
      this.elements.startBtn.style.display = 'none';
      this.elements.pauseBtn.style.display = 'block';
      this.elements.statusText.textContent = this.getStatusText();

      this.timer = setInterval(() => {
        this.timeLeft--;
        this.updateDisplay();
        this.updateProgress();

        if (this.timeLeft <= 0) {
          this.complete();
        }
      }, 1000);
    }
  }

  pause() {
    if (this.isRunning) {
      this.isRunning = false;
      clearInterval(this.timer);
      this.elements.startBtn.style.display = 'block';
      this.elements.pauseBtn.style.display = 'none';
      this.elements.statusText.textContent = '已暂停';
    }
  }

  reset() {
    this.isRunning = false;
    clearInterval(this.timer);
    this.timeLeft = this.totalTime;
    this.elements.startBtn.style.display = 'block';
    this.elements.pauseBtn.style.display = 'none';
    this.elements.statusText.textContent = this.getStatusText(true);
    this.updateDisplay();
    this.updateProgress();
  }

  switchMode(btn) {
    this.elements.modeBtns.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    const mode = btn.dataset.mode;
    const minutes = parseInt(btn.dataset.time);

    this.currentMode = mode;
    this.totalTime = minutes * 60;

    document.body.className = `mode-${mode}`;

    this.reset();
  }

  complete() {
    this.isRunning = false;
    clearInterval(this.timer);

    this.playNotificationSound();
    ipcRenderer.send('timer-complete', this.currentMode);

    if (this.currentMode === 'work') {
      this.completedSessions++;
      this.totalFocusMinutes += Math.floor(this.totalTime / 60);
      this.saveStats();
      this.updateStats();
    }

    this.elements.statusText.textContent = '时间到！';
    this.elements.startBtn.style.display = 'block';
    this.elements.pauseBtn.style.display = 'none';
  }

  updateDisplay() {
    const minutes = Math.floor(this.timeLeft / 60);
    const seconds = this.timeLeft % 60;

    this.elements.minutes.textContent = String(minutes).padStart(2, '0');
    this.elements.seconds.textContent = String(seconds).padStart(2, '0');

    document.title = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')} - 番茄时钟`;
  }

  updateProgress() {
    const progress = (this.totalTime - this.timeLeft) / this.totalTime;
    const offset = this.circumference - progress * this.circumference;
    this.elements.progressCircle.style.strokeDashoffset = offset;
  }

  getStatusText(reset = false) {
    if (reset) {
      switch (this.currentMode) {
        case 'work': return '准备专注';
        case 'shortBreak': return '准备短休息';
        case 'longBreak': return '准备长休息';
      }
    }

    switch (this.currentMode) {
      case 'work': return '专注中...';
      case 'shortBreak': return '休息中...';
      case 'longBreak': return '长休息中...';
    }
  }

  playNotificationSound() {
    const audio = this.elements.notificationSound;
    audio.currentTime = 0;
    audio.play().catch(() => {
      console.log('音频播放被阻止');
    });
  }

  saveStats() {
    localStorage.setItem('pomodoroCompletedSessions', this.completedSessions);
    localStorage.setItem('pomodoroFocusMinutes', this.totalFocusMinutes);
  }

  loadStats() {
    this.completedSessions = parseInt(localStorage.getItem('pomodoroCompletedSessions')) || 0;
    this.totalFocusMinutes = parseInt(localStorage.getItem('pomodoroFocusMinutes')) || 0;
    this.updateStats();
  }

  updateStats() {
    this.elements.completedCount.textContent = this.completedSessions;
    this.elements.focusMinutes.textContent = this.totalFocusMinutes;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new PomodoroTimer();
});
