import request from './request'

export function loginApi(data) {
  return request({
    url: '/auth/login',
    method: 'post',
    data
  })
}

export function logoutApi() {
  return request({
    url: '/auth/logout',
    method: 'post'
  })
}

export function registerApi(data) {
  return request({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export function getProfileApi() {
  return request({
    url: '/auth/profile',
    method: 'get'
  })
}

export function updateProfileApi(data) {
  return request({
    url: '/auth/profile',
    method: 'put',
    data
  })
}

export function getRolesApi() {
  return request({
    url: '/auth/roles',
    method: 'get'
  })
}

export function getPermissionsApi() {
  return request({
    url: '/auth/permissions',
    method: 'get'
  })
}

export function getUsersApi(params) {
  return request({
    url: '/auth/users',
    method: 'get',
    params
  })
}

export function getUserApi(id) {
  return request({
    url: `/auth/users/${id}`,
    method: 'get'
  })
}

export function updateUserApi(id, data) {
  return request({
    url: `/auth/users/${id}`,
    method: 'put',
    data
  })
}

export function deleteUserApi(id) {
  return request({
    url: `/auth/users/${id}`,
    method: 'delete'
  })
}
