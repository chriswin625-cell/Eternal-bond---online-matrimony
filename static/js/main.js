// ============================================================
// Eternal Bond Matrimonial - Client-side Controller
// ============================================================

let activeChatTargetId = null;
let chatPollInterval = null;

function switchTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    
    const target = document.getElementById(tabId);
    if (target) {
        target.classList.add('active');
    }
    
    if (window.event && window.event.currentTarget) {
        window.event.currentTarget.classList.add('active');
    }
    
    if (tabId !== 'chats-tab') {
        closeChatWindow();
    }
}

function expressInterest(targetId, action, isRequestPanel = false) {
    fetch('/api/interest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_id: targetId, action: action })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast(data.message, 'success');

            if (isRequestPanel) {
                const item = document.getElementById(`request-item-${targetId}`);
                if (item) item.remove();
                return;
            }

            const recCard = document.getElementById(`connection-received-${targetId}`);
            const sentCard = document.getElementById(`connection-sent-${targetId}`);

            if (recCard) {
                recCard.innerHTML = `<p class="text-success text-sm py-2"><i class="fa-solid fa-circle-check"></i> ${data.message}</p>`;
                setTimeout(() => recCard.remove(), 1500);
            }
            if (sentCard && action === 'cancel') {
                sentCard.innerHTML = `<p class="text-muted text-sm py-2"><i class="fa-solid fa-trash"></i> Cancelled</p>`;
                setTimeout(() => sentCard.remove(), 1500);
            }

            // Update profile action wrapper if on profile page
            const wrapper = document.getElementById(`profile-action-wrapper-${targetId}`);
            if (wrapper) {
                if (action === 'send') {
                    wrapper.innerHTML = `<button class="btn btn-outline-secondary btn-block btn-lg" disabled><i class="fa-solid fa-hourglass-half"></i> Request Pending</button>`;
                } else if (action === 'accept') {
                    wrapper.innerHTML = `
                        <div class="connection-active-badge mb-3"><i class="fa-solid fa-circle-check text-success"></i> Connected Profile</div>
                        <a href="/connections" class="btn btn-success btn-block mb-2"><i class="fa-solid fa-comments"></i> Send Message</a>
                    `;
                } else if (action === 'remove') {
                    wrapper.innerHTML = `<button class="btn btn-primary btn-block btn-lg" onclick="expressInterest(${targetId}, 'send')"><i class="fa-solid fa-heart"></i> Express Interest</button>`;
                }
            }

            // Update matches listing button
            const matchBtnWrap = document.getElementById(`interest-wrapper-${targetId}`);
            if (matchBtnWrap && action === 'send') {
                matchBtnWrap.innerHTML = `<button class="btn btn-outline-secondary btn-sm" disabled><i class="fa-solid fa-hourglass-half"></i> Pending</button>`;
            }
        } else {
            showToast(data.error || 'Request failed.', 'danger');
        }
    })
    .catch(() => showToast('Server connection failed.', 'danger'));
}

function disconnectConnection(targetId) {
    if (!confirm('Are you sure you want to disconnect? You will no longer be mutual connections.')) return;
    expressInterest(targetId, 'remove');
}

function confirmRemoveConnection() {
    const targetId = document.getElementById('chat-target-id').value;
    if (!targetId) return;
    if (confirm('Disconnect this contact? Your active conversation will be closed.')) {
        expressInterest(parseInt(targetId), 'remove');
        closeChatWindow();
        const contactItem = document.getElementById(`contact-item-${targetId}`);
        if (contactItem) contactItem.remove();
    }
}

function toggleBlock(targetId, action) {
    const promptMsg = action === 'block' 
        ? 'Are you sure you want to block this user? They will not be able to find your profile or message you.' 
        : 'Do you want to unblock this user?';

    if (!confirm(promptMsg)) return;

    fetch('/api/block', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_id: targetId, action: action })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast(data.message, 'success');
            setTimeout(() => window.location.reload(), 1000);
        } else {
            showToast(data.error || 'Block operation failed.', 'danger');
        }
    })
    .catch(() => showToast('Server request failed.', 'danger'));
}

function blockCurrentProfile(targetId) {
    toggleBlock(targetId, 'block');
}

function confirmBlockUser() {
    const targetId = document.getElementById('chat-target-id').value;
    if (targetId) {
        toggleBlock(parseInt(targetId), 'block');
    }
}

function openChat(targetId, targetName, avatarText, avatarColor, profilePic = '') {
    if (chatPollInterval) clearInterval(chatPollInterval);
    activeChatTargetId = targetId;

    document.querySelectorAll('.chat-contact-item').forEach(el => el.classList.remove('active'));
    const item = document.getElementById(`contact-item-${targetId}`);
    if (item) item.classList.add('active');

    document.getElementById('chat-empty-state').classList.add('hidden');
    document.getElementById('chat-active-window').classList.remove('hidden');

    document.getElementById('chat-header-name').innerText = targetName;
    const headerAvatar = document.getElementById('chat-header-avatar');
    if (profilePic && profilePic !== 'None' && profilePic !== '') {
        headerAvatar.innerHTML = `<img src="/static/${profilePic}" alt="${targetName}" style="width:100%;height:100%;border-radius:50%;object-fit:cover;display:block;">`;
        headerAvatar.style.backgroundColor = 'transparent';
    } else {
        headerAvatar.innerHTML = avatarText;
        headerAvatar.style.backgroundColor = avatarColor || '#B76E79';
    }

    const viewProfBtn = document.getElementById('view-profile-chat-btn');
    const removeConnBtn = document.getElementById('remove-conn-btn');
    const blockBtn = document.getElementById('block-user-btn');

    viewProfBtn.href = `/profile/${targetId}`;

    // If chatting with Helpdesk Admin, hide matrimonial disconnect/block controls
    if (avatarText === 'ADM') {
        if (removeConnBtn) removeConnBtn.style.display = 'none';
        if (blockBtn) blockBtn.style.display = 'none';
        document.getElementById('chat-header-status').innerHTML = `<span class="badge badge-admin-verified">Official Support</span>`;
    } else {
        if (removeConnBtn) removeConnBtn.style.display = 'inline-flex';
        if (blockBtn) blockBtn.style.display = 'inline-flex';
        document.getElementById('chat-header-status').innerHTML = `<span class="dot-green"></span> Active`;
    }

    document.getElementById('chat-target-id').value = targetId;
    fetchChatHistory(targetId);

    chatPollInterval = setInterval(() => {
        fetchChatHistory(targetId, false);
    }, 3000);
}

function closeChatWindow() {
    activeChatTargetId = null;
    if (chatPollInterval) clearInterval(chatPollInterval);
    const emptyState = document.getElementById('chat-empty-state');
    const activeWindow = document.getElementById('chat-active-window');
    if (emptyState && activeWindow) {
        emptyState.classList.remove('hidden');
        activeWindow.classList.add('hidden');
    }
}

function fetchChatHistory(targetId, shouldScroll = true) {
    fetch(`/api/chat?target_id=${targetId}`)
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            const container = document.getElementById('chat-messages-container');
            const wasAtBottom = container.scrollHeight - container.clientHeight <= container.scrollTop + 60;
            
            let html = '';
            if (data.messages.length === 0) {
                html = `
                    <div class="text-center py-5 text-muted">
                        <i class="fa-solid fa-handshake-angle d-block mb-2 font-lg text-gold"></i>
                        <p class="text-sm">Conversation initialized. Write your message below.</p>
                    </div>`;
            } else {
                data.messages.forEach(msg => {
                    const isOutgoing = msg.sender_id !== targetId;
                    html += `
                        <div class="chat-bubble ${isOutgoing ? 'sent' : 'received'}">
                            <div class="msg-content">${escapeHTML(msg.message_text)}</div>
                            <span class="chat-time">${msg.sent_at}</span>
                        </div>`;
                });
            }
            container.innerHTML = html;
            if (shouldScroll || wasAtBottom) {
                container.scrollTop = container.scrollHeight;
            }
        }
    })
    .catch(() => {});
}

function sendMessage(e) {
    e.preventDefault();
    const targetId = document.getElementById('chat-target-id').value;
    const input = document.getElementById('chat-message-input');
    const text = input.value.trim();
    if (!text || !targetId) return;

    input.value = '';
    fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_id: parseInt(targetId), message_text: text })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            fetchChatHistory(targetId, true);
        } else {
            showToast(data.error || 'Could not deliver message.', 'danger');
        }
    })
    .catch(() => showToast('Message delivery failed.', 'danger'));
}

function showToast(msg, type = 'info') {
    let container = document.querySelector('.flash-messages-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'container flash-messages-container';
        const main = document.querySelector('.main-content');
        if (main) main.prepend(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} fade-in`;
    const icon = type === 'success' ? 'fa-circle-check' : (type === 'danger' ? 'fa-circle-exclamation' : 'fa-circle-info');
    toast.innerHTML = `
        <i class="fa-solid ${icon}"></i>
        <span>${msg}</span>
        <button class="alert-close-btn" onclick="this.parentElement.remove();">&times;</button>
    `;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag] || tag)
    );
}

// Image upload previews
document.addEventListener('DOMContentLoaded', function() {
    const picBox = document.getElementById('profile_pic_preview');
    if (picBox) {
        picBox.addEventListener('click', () => {
            const input = document.getElementById('profile_pic_input');
            if (input) input.click();
        });
    }
    for (let i = 1; i <= 5; i++) {
        const box = document.getElementById(`photo${i}_preview`);
        if (box) {
            box.addEventListener('click', () => {
                const input = document.getElementById(`photo${i}_input`);
                if (input) input.click();
            });
        }
    }
});

function previewImage(input, previewId, isGallery = false) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        reader.onload = function(e) {
            const box = document.getElementById(previewId);
            if (box) {
                box.innerHTML = `
                    <img src="${e.target.result}" alt="Preview" style="width:100%;height:100%;object-fit:cover;display:block;">
                    <div class="upload-hover-overlay"><i class="fa-solid fa-pen"></i><span>Replace</span></div>
                `;
            }
        };
        reader.readAsDataURL(input.files[0]);
    }
}

function openLightbox(src) {
    const modal = document.getElementById('gallery-lightbox');
    const img = document.getElementById('lightbox-img');
    if (modal && img) {
        img.src = src;
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function closeLightbox() {
    const modal = document.getElementById('gallery-lightbox');
    if (modal) {
        modal.classList.remove('active');
        document.body.style.overflow = '';
    }
}
