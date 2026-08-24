import request from './index'
import type {
  LoginResponse,
  User,
  UserCreate,
  UserLogin
} from '../type/types'

export async function register(data: UserCreate): Promise<User> {
  const response = await request.post<User>('/auth/register', data)
  return response.data
}

export async function login(data: UserLogin): Promise<LoginResponse> {
  const body = new URLSearchParams()
  body.append('username', data.username)
  body.append('password', data.password)

  const response = await request.post<LoginResponse>('/auth/login', body)
  return response.data
}

export async function getCurrentUser(): Promise<User> {
  const response = await request.get<User>('/auth/me')
  return response.data
}