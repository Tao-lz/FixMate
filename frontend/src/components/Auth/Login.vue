<template>
    <div class="login-container">
        <el-card class="login-card">
            <template #header>
                <div class="card-header">
                    <h2>登录</h2>
                </div>
            </template>

            <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
                <!-- :是v-bind的简写，传入的是响应式变量 -->
                <el-form-item label="用户名" prop="username">
                    <el-input v-model="form.username" placeholder="请输入用户名" />
                </el-form-item>

                <el-form-item label="密码" prop="password">
                    <el-input v-model="form.password" placeholder="请输入密码" type="password" show-password />
                </el-form-item>

                <el-form-item>
                    <!-- loading.value=true时，按钮转圈，禁止重复点击 -->
                    <el-button type="primary" @click="handleLogin" :loading="loading" style="width:100%">
                        登录
                    </el-button>
                </el-form-item>
                <el-form-item>
                    <p>还没有账号？<router-link to="/register">立即注册</router-link></p>
                </el-form-item>
            </el-form>
        </el-card>
    </div>
</template>

<!-- setup：vue3编译语法糖，不用return，直接在template中使用变量 -->
<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref<FormInstance>()/* <FormInstance>:ts泛型标注，限定这个ref绑定的对象必须是ElementPlus的Form实例 。（）表示初始值为undefined*/
const loading = ref(false)

// 登录表单数据
const form = reactive({
    username:'',
    password:'',
})

// 登录表单校验规则
const rules : FormRules = {
    username:[{
        required:true,
        message:'请输入用户名',
        trigger:'blur'/* 失去焦点时触发验验 */
    }],
    password:[{
        required:true,
        message:'请输入密码',
        trigger:'blur'
    }]
}

async function handleLogin() {
    if (!formRef.value) return
    // .validate()方法：校验表单数据是否符合规则
    await formRef.value.validate(async (valid) => {
        if (!valid) return

        loading.value = true
        try {
            // 调用pinia里面封装好的登录方法（内部调用后端接口、保存token）
await authStore.login({
                username:form.username,
                password:form.password
            })
            ElMessage.success('登录成功')
            setTimeout(() => {
                router.push('/chat')
            }, 0);
        } catch (error:any) {
            // 请求报错，弹出后端返回的提示，如果没有则默认文字
            ElMessage.error(error.response?.data?.detail || '登录失败')
        } finally {
            loading.value = false
        }
    })
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 400px;
}

.card-header {
  text-align: center;
}
</style>


