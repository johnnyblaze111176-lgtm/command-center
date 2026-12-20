// Launch-gate reference. This module is not a deployed payment endpoint.
// The adapter must use StripeClient, verify webhook signatures and a durable private store.
export const SKU = 'quizdeck-host-kit-v1';
export function validatePaidSession({session, lineItems, expectedPrice, expectedPaymentLink, livemode}) {
  if (!session || !Array.isArray(lineItems) || typeof expectedPrice !== 'string' || !expectedPrice || !expectedPaymentLink || typeof livemode !== 'boolean') return {ok:false,reason:'configuration'};
  if (typeof session.id !== 'string' || !session.id.startsWith(livemode ? 'cs_live_' : 'cs_test_') || session.livemode !== livemode) return {ok:false,reason:'wrong environment'};
  if (session.mode !== 'payment' || session.status !== 'complete' || session.payment_status !== 'paid') return {ok:false,reason:'not paid'};
  if (session.payment_link !== expectedPaymentLink || session.metadata?.sku !== SKU) return {ok:false,reason:'wrong checkout'};
  if (session.currency !== 'usd' || !Number.isInteger(session.amount_total) || session.amount_total < 900) return {ok:false,reason:'amount'};
  if (lineItems.length !== 1 || lineItems[0].price?.id !== expectedPrice || lineItems[0].quantity !== 1 || lineItems[0].amount_subtotal !== 900) return {ok:false,reason:'wrong item'};
  return {ok:true,record:{sku:SKU,session_id:session.id,mode:livemode?'live':'sandbox',amount_total:session.amount_total,currency:'usd',payment_intent:typeof session.payment_intent==='string'?session.payment_intent:null,fulfilled_at:new Date().toISOString()}};
}
export async function fulfillStripeEvent({event, stripe, putIfAbsent, config}){
  if (!event || !['checkout.session.completed','checkout.session.async_payment_succeeded'].includes(event.type)) return {ok:false,reason:'ignored event'};
  // This caller is responsible for verifying event signature BEFORE passing the event.
  const id=event.data?.object?.id;
  if(typeof id!=='string'||!/^cs_(test|live)_[A-Za-z0-9]+$/.test(id))return {ok:false,reason:'invalid session'};
  const session=await stripe.checkout.sessions.retrieve(id);
  const items=await stripe.checkout.sessions.listLineItems(id,{limit:2});
  if(items.has_more)return {ok:false,reason:'wrong item count'};
  const result=validatePaidSession({session,lineItems:items.data,...config});
  if(!result.ok)return result;
  // Atomic upsert keyed by mode + Checkout Session. No email address, billing
  // address, card data, or test revenue is published in public telemetry.
  await putIfAbsent(result.record.mode+'/'+id,result.record);
  return {ok:true,mode:result.record.mode};
}
