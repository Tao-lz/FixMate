<template>
    <div class="register-container">
        <el-card class="register-card">
            <template #header><!-- header插槽,把里面的内容渲染到卡片的顶部 -->
                <div class="card-header">
                    <h2>注册</h2>
                </div>
            </template>

            <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
                <el-form-item label="用户名" prop="username">
                    <el-input v-model="form.username" placeholder="请输入用户名" />
                </el-form-item>

                <el-form-item label="邮箱" prop="email">
                    <el-input v-model="form.email" placeholder="请输入邮箱" />
                </el-form-item>

                <el-form-item label="密码" prop="password">
                    <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
                </el-form-item>

                <el-form-item label="确认密码" prop="confirmPassword">
                    <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" show-password />
                </el-form-item>

                <el-form-item>
                    <el-button type="primary" @click="handleRegister" :loading="loading" style="width:100%">
                    注册
                    </el-button>
                </el-form-item>

                <el-form-item>
                    <p>已有账号？<router-link to="/login">立即登录</router-link></p>
                </el-form-item>

            </el-form>
        </el-card>
    </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref<FormInstance | null>(null) // TS明确知道：formRef.value 是表单实例，拥有 validate()、resetFields()方法，有完整代码提示，不会乱报错
const loading = ref(false)

const form = reactive({
    username:"",
    password:"",
    email:"",
    confirmPassword:""
})

const rules:FormRules = {
    username:[
        {required:true,message:'请输入用户名',trigger:'blur'},
        {min:3,max:50,message:"用户名长度为3到50个字符",trigger:'blur'}
    ],
    email:[
        {required:true,message:'请输入邮箱',trigger:'blur'},
        {type:'email',message:'请输入正确的邮箱格式',trigger:'blur'}
    ],
    password:[
        {required:true,message:'请输入密码',trigger:'blur'},
        {min:8,max:30,message:'密码长度为8到30个字符',trigger:'blur'}
    ],
    confirmPassword:[
        {required:true,message:'请再次输入密码',trigger:'blur'},
        {
            validator:(_rule,value,callback) => {
                if (value !== form.password) {
                    callback(new Error("两次输入密码不一致")) 
                } else {
                    callback()
                }
            },trigger:'blur'
        }
    ]
}
async function handleRegister() {
    if (!formRef.value) return
    await formRef.value.validate(async (valid) => {
        if (!valid) return
        loading.value = true
        try{
            await authStore.register({
                username:form.username,
                password:form.password,
                email:form.email
            })
            ElMessage.success("注册成功,请登录")
            router.push("/login")
        } catch (error:any) {
            ElMessage.error(error.response?.data?.detail || '注册失败')
        } finally {
            loading.value = false
        }
    })
}

</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-card {
  width: 400px;
}

.card-header {
  text-align: center;
}
</style>