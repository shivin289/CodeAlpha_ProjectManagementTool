document.addEventListener('DOMContentLoaded', function () {
  const board = document.getElementById('board');
  if (!board) return;

  const projectId = board.dataset.projectId;
  let draggedCard = null;

  // --- Drag and drop ---
  document.querySelectorAll('.task-card').forEach(card => {
    card.addEventListener('dragstart', (e) => {
      draggedCard = card;
      e.dataTransfer.effectAllowed = 'move';
      setTimeout(() => card.style.opacity = '0.4', 0);
    });
    card.addEventListener('dragend', () => {
      card.style.opacity = '1';
      draggedCard = null;
    });
  });

  document.querySelectorAll('.column-drop').forEach(dropzone => {
    dropzone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
    dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
    dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      if (!draggedCard) return;
      const taskId = draggedCard.dataset.taskId;
      const columnId = dropzone.dataset.columnId;
      dropzone.appendChild(draggedCard);
      updateColumnCounts();

      fetch(`/task/${taskId}/move/`, {
        method: 'POST',
        headers: {
          'X-CSRFToken': getCookie('csrftoken'),
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `column_id=${columnId}`,
      });
    });
  });

  function updateColumnCounts() {
    document.querySelectorAll('.column').forEach(col => {
      const count = col.querySelectorAll('.task-card').length;
      const badge = col.querySelector('.column-count');
      if (badge) badge.textContent = count;
    });
  }

  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return '';
  }

  // --- Quick add task toggle ---
  document.querySelectorAll('.add-task-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const form = document.getElementById(`quick-form-${btn.dataset.columnId}`);
      if (form) form.classList.toggle('open');
    });
  });

  // --- WebSocket for live updates ---
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  const socket = new WebSocket(`${protocol}://${window.location.host}/ws/board/${projectId}/`);

  socket.onmessage = function (e) {
    const data = JSON.parse(e.data);
    showLiveBanner(data.event);
    if (['task_created', 'task_moved', 'task_deleted', 'member_added'].includes(data.event)) {
      setTimeout(() => window.location.reload(), 900);
    }
  };

  function showLiveBanner(eventType) {
    const labels = {
      task_created: 'A new task was added',
      task_moved: 'A task was moved',
      task_deleted: 'A task was deleted',
      comment_added: 'New comment posted',
      member_added: 'A new member joined',
    };
    const el = document.getElementById('live-banner');
    if (!el) return;
    el.textContent = labels[eventType] || 'Board updated';
    el.classList.add('show');
    setTimeout(() => el.classList.remove('show'), 2500);
  }
});
