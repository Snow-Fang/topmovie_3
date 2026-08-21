<script setup>
import { computed, onMounted, ref } from 'vue'
import { KeyRound, Save, ShieldCheck, UserCog, Users, X } from 'lucide-vue-next'
import { adminApi } from '../api/admin'

const loading = ref(true)
const error = ref('')
const activeSection = ref('users')
const users = ref([])
const roles = ref([])
const rights = ref([])

const showUserModal = ref(false)
const showRoleModal = ref(false)
const selectedUser = ref(null)
const selectedRole = ref(null)
const selectedRoleIds = ref([])
const selectedRightIds = ref([])
const saving = ref(false)
const modalError = ref('')

const roleMap = computed(() => {
  const map = {}
  for (const role of roles.value) map[role.code] = role
  return map
})

const rightMap = computed(() => {
  const map = {}
  for (const right of rights.value) map[right.code] = right
  return map
})

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [userData, roleData, rightData] = await Promise.all([
      adminApi.listUsers(),
      adminApi.listRoles(),
      adminApi.listRights(),
    ])
    users.value = userData
    roles.value = roleData
    rights.value = rightData
  } catch (err) {
    error.value = err.message || '加载失败'
  } finally {
    loading.value = false
  }
}

function openUserModal(user) {
  selectedUser.value = user
  modalError.value = ''
  selectedRoleIds.value = user.roles
    .map((code) => roleMap.value[code]?.id)
    .filter((id) => id !== undefined)
  showUserModal.value = true
}

function closeUserModal() {
  showUserModal.value = false
  selectedUser.value = null
}

async function saveUserRoles() {
  saving.value = true
  modalError.value = ''
  try {
    await adminApi.updateUserRoles(selectedUser.value.id, selectedRoleIds.value)
    closeUserModal()
    await loadAll()
  } catch (err) {
    modalError.value = err.message || '保存失败'
  } finally {
    saving.value = false
  }
}

function openRoleModal(role) {
  selectedRole.value = role
  modalError.value = ''
  selectedRightIds.value = role.rights
    .map((code) => rightMap.value[code]?.id)
    .filter((id) => id !== undefined)
  showRoleModal.value = true
}

function closeRoleModal() {
  showRoleModal.value = false
  selectedRole.value = null
}

async function saveRoleRights() {
  saving.value = true
  modalError.value = ''
  try {
    await adminApi.updateRoleRights(selectedRole.value.id, selectedRightIds.value)
    closeRoleModal()
    await loadAll()
  } catch (err) {
    modalError.value = err.message || '保存失败'
  } finally {
    saving.value = false
  }
}

onMounted(loadAll)
</script>

<template>
  <div>
    <header class="topbar">
      <div>
        <h1>权限管理</h1>
        <p class="subtitle">用户角色与角色权限分配</p>
      </div>
      <button class="btn ghost" type="button" @click="loadAll">
        <Save :size="16" />
        刷新
      </button>
    </header>

    <p v-if="error" class="error">{{ error }}</p>

    <nav class="view-tabs">
      <button
        type="button"
        :class="{ active: activeSection === 'users' }"
        @click="activeSection = 'users'"
      >
        <Users :size="16" />
        用户角色
      </button>
      <button
        type="button"
        :class="{ active: activeSection === 'roles' }"
        @click="activeSection = 'roles'"
      >
        <ShieldCheck :size="16" />
        角色权限
      </button>
    </nav>

    <div v-if="loading" class="state">加载中...</div>

    <section v-else-if="activeSection === 'users'" class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>用户名</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td class="mono">{{ user.id }}</td>
            <td class="title">{{ user.username }}</td>
            <td>{{ user.email }}</td>
            <td>
              <span v-for="code in user.roles" :key="code" class="chip" :class="code === 'admin' ? 'admin' : 'user'">
                {{ roleMap[code]?.name || code }}
              </span>
              <span v-if="!user.roles.length" class="muted">未分配</span>
            </td>
            <td>{{ user.is_active ? '启用' : '停用' }}</td>
            <td>
              <button class="btn ghost" type="button" @click="openUserModal(user)">
                <UserCog :size="16" />
                分配角色
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <section v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>角色</th>
            <th>编码</th>
            <th>权限</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="role in roles" :key="role.id">
            <td class="mono">{{ role.id }}</td>
            <td class="title">{{ role.name }}</td>
            <td class="mono">{{ role.code }}</td>
            <td>
              <span v-for="code in role.rights" :key="code" class="chip">
                {{ rightMap[code]?.name || code }}
              </span>
            </td>
            <td>
              <button class="btn ghost" type="button" @click="openRoleModal(role)">
                <KeyRound :size="16" />
                分配权限
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <div v-if="showUserModal" class="modal-overlay" @click.self="closeUserModal">
      <section class="modal">
        <div class="modal-head">
          <h2>分配角色：{{ selectedUser?.username }}</h2>
          <button class="icon-btn" type="button" @click="closeUserModal">
            <X :size="16" />
          </button>
        </div>
        <div class="check-list">
          <label v-for="role in roles" :key="role.id">
            <input v-model="selectedRoleIds" type="checkbox" :value="role.id" />
            <span>{{ role.name }}（{{ role.code }}）</span>
          </label>
        </div>
        <p v-if="modalError" class="error">{{ modalError }}</p>
        <div class="modal-actions">
          <button class="btn ghost" type="button" @click="closeUserModal">取消</button>
          <button class="btn primary" type="button" :disabled="saving" @click="saveUserRoles">
            {{ saving ? '保存中...' : '保存' }}
          </button>
        </div>
      </section>
    </div>

    <div v-if="showRoleModal" class="modal-overlay" @click.self="closeRoleModal">
      <section class="modal">
        <div class="modal-head">
          <h2>分配权限：{{ selectedRole?.name }}</h2>
          <button class="icon-btn" type="button" @click="closeRoleModal">
            <X :size="16" />
          </button>
        </div>
        <div class="check-list">
          <label v-for="right in rights" :key="right.id">
            <input v-model="selectedRightIds" type="checkbox" :value="right.id" />
            <span>{{ right.name }}（{{ right.code }}）</span>
          </label>
        </div>
        <p v-if="modalError" class="error">{{ modalError }}</p>
        <div class="modal-actions">
          <button class="btn ghost" type="button" @click="closeRoleModal">取消</button>
          <button class="btn primary" type="button" :disabled="saving" @click="saveRoleRights">
            {{ saving ? '保存中...' : '保存' }}
          </button>
        </div>
      </section>
    </div>
  </div>
</template>
