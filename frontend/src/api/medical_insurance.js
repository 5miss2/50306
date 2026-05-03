import request from './request'

export function verifyCardApi(data) {
  return request({
    url: '/medical-insurance/cards/verify',
    method: 'post',
    data
  })
}

export function getCardsApi(params) {
  return request({
    url: '/medical-insurance/cards',
    method: 'get',
    params
  })
}

export function createCardApi(data) {
  return request({
    url: '/medical-insurance/cards',
    method: 'post',
    data
  })
}

export function calculateSettlementApi(data) {
  return request({
    url: '/medical-insurance/settlements/calculate',
    method: 'post',
    data
  })
}

export function createSettlementApi(data) {
  return request({
    url: '/medical-insurance/settlements',
    method: 'post',
    data
  })
}

export function getSettlementsApi(params) {
  return request({
    url: '/medical-insurance/settlements',
    method: 'get',
    params
  })
}

export function getSettlementApi(id) {
  return request({
    url: `/medical-insurance/settlements/${id}`,
    method: 'get'
  })
}
