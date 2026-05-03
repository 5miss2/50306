import request from './request'

export function getDrugCategoriesApi() {
  return request({
    url: '/drugs/categories',
    method: 'get'
  })
}

export function createDrugCategoryApi(data) {
  return request({
    url: '/drugs/categories',
    method: 'post',
    data
  })
}

export function updateDrugCategoryApi(id, data) {
  return request({
    url: `/drugs/categories/${id}`,
    method: 'put',
    data
  })
}

export function deleteDrugCategoryApi(id) {
  return request({
    url: `/drugs/categories/${id}`,
    method: 'delete'
  })
}

export function getDrugsApi(params) {
  return request({
    url: '/drugs',
    method: 'get',
    params
  })
}

export function getDrugApi(id) {
  return request({
    url: `/drugs/${id}`,
    method: 'get'
  })
}

export function createDrugApi(data) {
  return request({
    url: '/drugs',
    method: 'post',
    data
  })
}

export function updateDrugApi(id, data) {
  return request({
    url: `/drugs/${id}`,
    method: 'put',
    data
  })
}

export function deleteDrugApi(id) {
  return request({
    url: `/drugs/${id}`,
    method: 'delete'
  })
}
